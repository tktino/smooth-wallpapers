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
    # A clapperboard with a red sign to play
    "video": ("""
    { float d = box2(p.xy - float2(0, -.26), float2(.94, .60), .20); ADD(puff(d, p.z, .16, .20), 10) ADD(puff(tri2(p.xy, float2(-.16, -.02), float2(-.16, -.50), float2(.28, -.26)) - .09, p.z - .19, .08, .09), 12) }
    { float2 q = rot(p.xy - float2(-.86, .40), .20); float x = q.x - .20, k = floor((q.x + .4 * q.y) / .36); ADD(puff(box2(q - float2(.88, .16), float2(.93, .17), .12), p.z, .11, .18), fmod(k + 8.0, 2.0) < .5 ? 11.0 : 10.0) (void) x; }
""", dye("4B3F66", "FFF0D6", "F0503C")),
    # The earth: blue sea, green land, a white pole
    "browser": ("""
    float3 q = float3(rot(p.xy, .35), p.z); float l = noise(q * 1.55 + float3(3.1, 7.7, 1.9)) + .35 * noise(q * 3.6 + 4.0); float k = smoothstep(.02, .10, l); ADD((length(p) - .94 - .035 * k) * .85, q.y > .87 ? 12.0 : (k > .5 ? 11.0 : 10.0))
""", dye("3B9BE8", "6BBF4A", "FFF6E6")),
    # A yellow folder with papers in it
    "files": ("""
    { float d = min(box2(p.xy - float2(0, -.02), float2(.96, .68), .16), box2(p.xy - float2(-.48, .62), float2(.40, .20), .14)); ADD(puff(d, p.z + .12, .10, .09), 11) } ADD(box(float3(rot(p.xy - float2(.06, .14), -.05), p.z), float3(.78, .60, .05), .04), 12)
    { float3 q = float3(p.x, p.y + .74, p.z - .16); q = float3(q.x, rot(q.yz, -.10)); ADD(puff(box2(q.xy - float2(0, .54), float2(.98, .55), .17), q.z, .13, .12), 10) }
""", dye("FFC03A", "E59A1C", "FFF3DE")),
    # A pad with a coral head and a pencil
    "notes": ("""
    float3 q = p + float3(.10, .04, 0); float d = box2(q.xy, float2(.74, .90), .18); ADD(puff(d, q.z, .13, .15), 10) ADD(max(puff(d - .012, q.z, .13, .165), .50 - q.y), 11) for (int i = 0; i < 4; i++) ADD(rod(q, float3(-.45, .28 - .26 * i, .15), float3(i == 3 ? .02 : .45, .28 - .26 * i, .15), .040), 12)
    { float3 s = float3(rot(p.xy - float2(.54, -.26), -.62), p.z - .27); ADD(cyl(s - float3(0, .16, 0), .125, .54, .05), 13) ADD(cyl(s - float3(0, .74, 0), .125, .07, .03), 14) ADD(cyl(s - float3(0, .87, 0), .120, .09, .07), 11) ADD(max(length(s.xz) - .125 * clamp((s.y + .74) / .36, .0, 1.0), max(s.y + .36, -.72 - s.y)) * .85, s.y < -.60 ? 15.0 : 10.0) }
""", dye("FFF0D2", "F0604A", "D9B78A", "FFB92E", "9CC3D9", "4A3A48")),
    # A calculator, mint, with cream keys
    "calculator": ("""
    float d = box2(p.xy, float2(.76, .98), .24); ADD(puff(d, p.z, .17, .20), 10) ADD(puff(box2(p.xy - float2(0, .56), float2(.54, .23), .10), p.z - .19, .05, .045), 11)
    { float2 g = p.xy - float2(0, -.33); float2 c = float2(clamp(round((g.x - .185) / .37), -1.0, 1.0) * .37 + .0, clamp(round(g.y / .33), -1.0, 1.0) * .33); c.x = clamp(round(g.x / .37), -1.0, 1.0) * .37; ADD(puff(box2(g - c, float2(.145, .125), .08), p.z - .20, .07, .075), c.x > .2 ? (c.y < -.2 ? 14.0 : 13.0) : 12.0) }
""", dye("4DBFA6", "2F5A63", "FFF1D6", "FFC23D", "F0604A")),
    # A game controller, lilac, with buttons in four colors
    "games": ("""
    float2 a = float2(abs(p.x), p.y); float d = smin(box2(p.xy - float2(0, .16), float2(.66, .36), .32), length((rot(a - float2(.70, -.12), .38)) * float2(1, .64)) - .32, .24); ADD(puff(d, p.z, .28, .27), 10)
    { float3 s = p - float3(-.50, .18, .26); ADD(min(rod(s, float3(-.13, 0, 0), float3(.13, 0, 0), .065), rod(s, float3(0, -.13, 0), float3(0, .13, 0), .065)), 11) } { float2 s = p.xy - float2(.50, .18); float2 c = abs(s.x) > abs(s.y) ? float2(sign(s.x) * .145, 0) : float2(0, sign(s.y) * .145); ADD(egg(float3(s - c, p.z - .26), float3(.080, .080, .07)), abs(s.x) > abs(s.y) ? (s.x > 0 ? 12.0 : 13.0) : (s.y > 0 ? 14.0 : 15.0)) }
    for (int i = -1; i < 2; i += 2) ADD(egg(p - float3(.20 * i, -.10, .27), float3(.125, .125, .09)), 11)
""", dye("8E78E0", "FFF1DA", "F0533F", "3F9BEA", "FFC02E", "5DBB63")),
    # An address book, green, with a cream figure and tabs
    "contacts": ("""
    float d = box2(p.xy - float2(-.08, 0), float2(.76, .96), .20); ADD(puff(d, p.z, .13, .18), 10) ADD(rod(p, float3(-.68, -.80, .04), float3(-.68, .80, .04), .150), 11) for (int i = 0; i < 3; i++) ADD(puff(box2(p.xy - float2(.74, .50 - .46 * i), float2(.17, .16), .08), p.z, .08, .10), 13.0 + i)
    { float3 s = p - float3(.05, 0, .19); ADD(egg(s - float3(0, .26, 0), float3(.21, .22, .10)), 12) float b = both(length((s.xy - float2(0, -.42)) * float2(.84, 1)) - .36, -s.y - .42, .10); ADD(puff(b, s.z, .09, .08), 12) }
""", dye("3FA86B", "2C7F55", "FFF1D6", "F0604A", "FFC23D", "4AA3E8")),
    # A brown wallet with a green note
    "wallet": ("""
    ADD(puff(box2(rot(p.xy - float2(-.08, .32), -.08), float2(.70, .36), .08), p.z + .10, .05, .05), 12) ADD(puff(box2(rot(p.xy - float2(.10, .26), .05), float2(.72, .34), .08), p.z + .0, .05, .05), 13) float d = box2(p.xy - float2(0, -.16), float2(.97, .64), .24); ADD(puff(d, p.z + .12, .13, .12), 11) ADD(max(puff(d, p.z - .04, .16, .22), p.y - .34), 10)
    ADD(puff(box2(p.xy - float2(.76, -.12), float2(.30, .18), .17), p.z - .24, .09, .08), 11) ADD(egg(p - float3(.66, -.12, .33), float3(.10, .10, .06)), 14)
""", dye("B5682F", "8A4A22", "7CC05A", "FFF0CF", "FFC23D")),
    # A bank with cream columns, a red gable and a coin
    "bank": ("""
    ADD(push(tri2(p.xy, float2(-.84, .38), float2(.84, .38), float2(0, .84)) - .11, p.z, .36, .11), 10) ADD(egg(p - float3(0, .57, .36), float3(.17, .17, .08)), 12) ADD(box(p - float3(0, .24, 0), float3(.88, .085, .34), .07), 11) { float x = clamp(round((p.x + .24) / .48), -1.0, 2.0) * .48 - .24; ADD(cyl(p - float3(x, -.22, .12), .135, .42, .06), 11) }
    ADD(box(p - float3(0, -.22, -.16), float3(.76, .44, .08), .04), 13) ADD(box(p + float3(0, .72, 0), float3(.94, .095, .38), .08), 11) ADD(box(p + float3(0, .89, 0), float3(1.03, .090, .46), .08), 14)
""", dye("E8563E", "FFF0D2", "FFC02E", "6E8FB8", "D9A56A")),
    # A basket with bread, an apple and a carrot top
    "shopping": ("""
    float3 q = p + float3(0, .42, 0); float k = clamp((q.y + .40) / .80, 0.0, 1.0); { float2 s = float2(q.x, q.z * 1.35); float r = length(s) - mix(.68, .92, k); float t = atan2(s.y, s.x); float weave = .022 * sin(t * 24) * sin(q.y * 22); ADD(max(r - weave, abs(q.y) - .40) * .68, 10) ADD(length(float2(r + (k - 1) * 0, q.y - .40)) * .72 - .070, 11) }
    { float t = length(float2(length(float2(p.x, max(p.y, -.02) - .0)) - .86, p.z)) - .070; ADD(max(t, -.04 - p.y), 11) } { float3 s = p - float3(-.30, .16, .10); s = float3(rot(s.xy, -.45), s.z); ADD(length(float3(s.x, s.y - clamp(s.y, -.34, .34), s.z)) - .150, 12) for (int i = -1; i < 3; i++) ADD(rod(s, float3(-.05, .13 * i - .03, .135), float3(.05, .13 * i + .03, .135), .026), 13.0 - 3.0) }
    ADD(egg(p - float3(.26, .08, .18), float3(.27, .255, .25)), 13) ADD(rod(p, float3(.26, .30, .18), float3(.31, .44, .18), .030), 11) { float3 s = p - float3(.29, .38, .18); ADD(leaf(s, .95, .24, .09), 14) }
""", dye("E0A254", "A9662F", "F0B45C", "E8412F", "6DB544")),
    # A small round aeroplane, cream and red
    "flights": ("""
    float3 q = float3(rot(p.xy, -.62), p.z); float2 a = float2(abs(q.x), q.y); ADD(length(float3(q.x, max(abs(q.y - .02) - .56, 0.0) * .62, q.z)) - .235, 10)
    { float2 c = a - float2(0, .16); float w = max(max(c.y + .50 * c.x, -(c.y + .40 + .30 * c.x)), c.x - .92); ADD(puff(w * .87, q.z + .04, .10, .10), 11) } { float2 c = a - float2(0, -.54); float w = max(max(c.y + .50 * c.x, -(c.y + .24 + .26 * c.x)), c.x - .42); ADD(puff(w * .87, q.z + .0, .08, .08), 11) } { float2 c = float2(q.y + .50, q.z); float w = max(max(c.x + .5 * c.y, -(c.x + .30 + .2 * c.y)), c.y - .40); ADD(max(puff(w * .87, q.x, .07, .07), -c.y), 11) }
    ADD(max(egg(q - float3(0, .56, .05), float3(.215, .26, .225)), abs(q.y - .64) - .075), 12) for (int i = 0; i < 3; i++) ADD(egg(q - float3(0, .30 - .24 * i, .225), float3(.065, .065, .035)), 12) for (int i = -1; i < 2; i += 2) ADD(length(float3(q.x - .44 * i, max(abs(q.y - .06) - .10, 0.0), q.z + .02)) - .115, 13)
""", dye("FFF1DA", "EB4F3C", "3E6FA3", "FFB92E")),
    # A small yellow car, round as a bun
    "car": ("""
    for (int i = -1; i < 2; i += 2) ADD(egg(p - float3(.64 * i, -.66, .06), float3(.20, .25, .34)), 13) { float2 a = float2(abs(p.x), p.y); float cab = smin(length((a - float2(0, .16)) * float2(.92, 1)) - .64, 10.0, .1); ADD(max(puff(cab, p.z + .08, .30, .42), -p.y - .1), 10) float g = max(length((a - float2(0, .16)) * float2(.92, 1)) - .50, .10 - a.y); ADD(puff(g, p.z - .28, .08, .10), 11) }
    ADD(puff(box2(p.xy - float2(0, -.24), float2(.98, .40), .36), p.z, .30, .52), 10) { float3 s = float3(abs(p.x) - .62, p.y + .14, p.z - .45); ADD(egg(s, float3(.20, .20, .13)), 12) ADD(egg(s - float3(0, 0, .08), float3(.125, .125, .08)), 14) } ADD(rod(p, float3(-.62, -.52, .47), float3(.62, -.52, .47), .085), 12) ADD(rod(p, float3(-.17, -.24, .52), float3(.17, -.24, .52), .045), 13)
""", dye("FFC02E", "8CCBF2", "FFF1DA", "4A3F52", "FFE08A")),
    # A toy locomotive: green boiler, red cab, brass chimney
    "train": ("""
    float3 q = p + float3(0, .02, 0); { float3 s = q - float3(-.26, -.06, 0); ADD(length(float3(max(abs(s.x) - .42, 0.0) * 1.6, s.yz)) - .37, 10) ADD(puff(length(s.yz) - .385, s.x - .08, .04, .05), 13) } ADD(box(q - float3(.50, .12, 0), float3(.34, .56, .42), .14), 11) ADD(box(q - float3(.50, .72, 0), float3(.44, .085, .50), .08), 14) ADD(box(q - float3(.50, .28, .40), float3(.17, .19, .05), .05), 12)
    { float3 s = q - float3(-.52, .46, 0); float k = clamp((s.y + .10) / .36, 0.0, 1.0); ADD(max(length(s.xz) - mix(.12, .20, k * k), abs(s.y - .08) - .22) * .85 - .02, 13) } ADD(egg(q - float3(-.08, .33, 0), float3(.16, .16, .16)), 13) ADD(box(q - float3(.0, -.50, 0), float3(.88, .085, .40), .07), 14) ADD(egg(q - float3(-.90, -.02, 0), float3(.10, .14, .14)), 13)
    for (int i = 0; i < 3; i++) { float R = i == 2 ? .28 : .21; float3 s = float3(q.x - (i == 0 ? -.58 : (i == 1 ? -.10 : .50)), q.y + .90 - R, q.z - .40); ADD(puff(length(s.xy) - R, s.z, .08, .10), 14) ADD(egg(s - float3(0, 0, .10), float3(R * .48, R * .48, .06)), 13) }
""", dye("3FA36B", "E9503B", "8CCBF2", "FFC23D", "5A3F4E")),
    # A suitcase, teal, with brown straps
    "travel": ("""
    float3 q = p + float3(0, .12, 0); float d = box2(q.xy, float2(.96, .68), .24); ADD(puff(d, q.z, .18, .30), 10) for (int i = -1; i < 2; i += 2) { ADD(max(puff(d - .022, q.z, .18, .325), abs(q.x - .52 * i) - .10), 11) ADD(puff(box2(q.xy - float2(.52 * i, .16), float2(.13, .10), .05), q.z - .33, .04, .035), 13) }
    { float b = box2(q.xy - float2(0, .72), float2(.32, .22), .18); ADD(max(length(float2(b, q.z)) - .080, .60 - q.y), 11) } ADD(egg(q - float3(0, -.08, .30), float3(.23, .23, .06)), 12) ADD(puff(star2(q.xy - float2(0, -.08), .15, .5) - .02, q.z - .35, .04, .03), 13)
""", dye("2BA59A", "A8622F", "FFF1D6", "FFC02E")),
    # A kettlebell with an orange band
    "fitness": ("""
    ADD(max(length(p - float3(0, -.30, 0)) - .68, -.92 - p.y), 10) { float2 a = float2(abs(p.x), p.y); float t = a.y > .46 ? abs(length(float2(a.x - clamp(a.x, 0.0, .16), a.y - .46)) - .36) : abs(a.x - .52 + .20 * (a.y - .46) * 0); ADD(max(length(float2(t, p.z)) - .125, -.05 - p.y), 11) } ADD(max(length(p - float3(0, -.30, 0)) - .695, abs(p.y + .30) - .15), 12) ADD(cyl(p + float3(0, .93, 0), .40, .06, .05), 11)
""", dye("3560A8", "2A3A66", "FF9A3C")),
    # A newspaper with a blue picture
    "news": ("""
    { float3 q = p - float3(.14, .06, -.12); ADD(puff(box2(q.xy, float2(.82, .84), .12), q.z, .08, .08), 14) } float3 q = p - float3(-.08, -.04, .04); ADD(puff(box2(q.xy, float2(.84, .88), .14), q.z, .10, .12), 10) ADD(rod(q, float3(-.56, .60, .11), float3(.56, .60, .11), .095), 11) ADD(puff(box2(q.xy - float2(-.32, .10), float2(.34, .28), .10), q.z - .115, .06, .05), 12) ADD(egg(q - float3(-.18, .22, .165), float3(.08, .08, .035)), 13)
    for (int i = 0; i < 3; i++) ADD(rod(q, float3(.22, .30 - .19 * i, .115), float3(.58, .30 - .19 * i, .115), .038), 14) for (int i = 0; i < 2; i++) ADD(rod(q, float3(-.60, -.40 - .19 * i, .115), float3(i ? .20 : .58, -.40 - .19 * i, .115), .038), 14)
""", dye("FFF0D6", "5A4458", "4AA3E8", "FFC02E", "CDA878")),
    # Three books, one on the other
    "books": ("""
    for (int i = 0; i < 3; i++) { float3 q = p - float3(i == 1 ? .08 : (i == 2 ? -.06 : 0.0), -.56 + .50 * i, 0); q = float3(rot(q.xz, i == 1 ? .20 : (i == 2 ? -.22 : 0.0)), q.y).xzy; float w_ = i == 2 ? .70 : .86; ADD(box(q, float3(w_, .235, .62), .10), 10.0 + i) ADD(box(q - float3(.05, 0, .04), float3(w_ + .0, .150, .60), .04), 13) ADD(max(box(q, float3(w_ + .012, .242, .632), .10), abs(q.x + w_ * .62) - .05), 14) }
""", dye("3F8FD9", "F0563F", "5DB563", "FFF1D6", "FFC02E")),
    # A cassette, coral, with a cream label
    "recorder": ("""
    float d = box2(p.xy, float2(1.0, .68), .18); ADD(puff(d, p.z, .13, .17), 10) ADD(puff(box2(p.xy - float2(0, .10), float2(.80, .40), .14), p.z - .16, .06, .05), 11) ADD(puff(box2(p.xy - float2(0, .04), float2(.52, .19), .18), p.z - .205, .06, .05), 12) for (int i = -1; i < 2; i += 2) { float2 s = p.xy - float2(.31 * i, .04); float a = atan2(s.y, s.x); ADD(puff(length(s) - .135 + .02 * cos(a * 6), p.z - .25, .05, .045), 11) }
    ADD(puff(max(abs(p.x) - .50 - .30 * (-.44 - p.y), abs(p.y + .55) - .11), p.z - .15, .06, .08), 13) for (int i = -1; i < 2; i += 2) ADD(egg(p - float3(.26 * i, -.54, .23), float3(.05, .05, .03)), 12)
""", dye("F0604A", "FFF1D6", "4A3A55", "C9402F")),
    # A microphone for the hand: cream head, blue shaft
    "podcasts": ("""
    float3 q = float3(rot(p.xy, .62), p.z); { float3 s = q - float3(0, .52, 0); float g = max(abs(sin(atan2(s.x, s.z) * 7)), abs(sin(s.y * 17))); ADD((length(s) - .48 - .018 * smoothstep(1.0, .75, g)) * .7, 10) } ADD(max(length(q - float3(0, .52, 0)) - .505, abs(q.y - .44) - .075), 12) { float k = clamp((q.y + 1.0) / 1.1, 0.0, 1.0); ADD(length(float3(q.x, q.y - clamp(q.y, -.86, .12), q.z)) - mix(.17, .27, k), 11) }
    ADD(egg(q - float3(0, -.18, .245), float3(.075, .12, .05)), 13)
""", dye("FFE6BC", "3F7FD0", "FFB92E", "F0533F")),
    # A radio of orange wood with a cream front
    "radio": ("""
    float3 q = p + float3(0, .16, 0); float d = box2(q.xy, float2(1.0, .66), .28); ADD(puff(d, q.z, .20, .32), 10) ADD(puff(d + .15, q.z - .30, .06, .06), 11) ADD(rod(p, float3(.58, .42, -.06), float3(.26, .98, -.06), .045), 14) ADD(egg(p - float3(.25, 1.0, -.06), float3(.085, .085, .085)), 12)
    { float2 g = q.xy - float2(-.36, 0); ADD(puff(length(g) - .34, q.z - .35, .07, .06), 13) for (int i = -1; i < 2; i++) ADD(rod(q, float3(-.36 - (i ? .15 : .20), .14 * i, .415), float3(-.36 + (i ? .15 : .20), .14 * i, .415), .035), 11) } for (int i = 0; i < 2; i++) ADD(egg(q - float3(.28 + .32 * i, -.20, .38), float3(.12, .12, .08)), i ? 12.0 : 14.0) ADD(puff(box2(q.xy - float2(.44, .20), float2(.28, .12), .08), q.z - .35, .05, .05), 14)
""", dye("E8843A", "FFEFD0", "F0533F", "6B4A3A", "4DB6A8")),
    # An old television with two antennas
    "tv": ("""
    float3 q = p + float3(0, .16, 0); float d = box2(q.xy, float2(1.0, .68), .30); ADD(rod(q, float3(-.42, -.62, 0), float3(-.56, -.86, .05), .085), 13) ADD(rod(q, float3(.42, -.62, 0), float3(.56, -.86, .05), .085), 13) ADD(puff(d, q.z, .22, .34), 10) ADD(puff(box2(q.xy - float2(-.20, 0), float2(.64, .48), .26), q.z - .31, .08, .08), 14) ADD(puff(box2(q.xy - float2(-.20, 0), float2(.54, .38), .22), q.z - .35, .16, .10), 11)
    for (int i = 0; i < 2; i++) ADD(egg(q - float3(.70, .24 - .34 * i, .34), float3(.12, .12, .09)), 12) ADD(rod(q, float3(0, .62, 0), float3(-.36, 1.08, 0), .045), 13) ADD(rod(q, float3(0, .62, 0), float3(.36, 1.08, 0), .045), 13) ADD(egg(q - float3(-.37, 1.10, 0), float3(.085, .085, .085)), 12) ADD(egg(q - float3(.37, 1.10, 0), float3(.085, .085, .085)), 12) ADD(puff(tri2(q.xy, float2(-.28, .14), float2(-.28, -.14), float2(-.04, 0)) - .06, q.z - .45, .05, .05), 14)
""", dye("F08A3C", "6CC4E8", "FFC23D", "7A4A34", "FFF1D6")),
    # Two bubbles with a letter each
    "translate": ("""
    { float2 a = p.xy - float2(-.34, .34); float d = box2(a, float2(.62, .54), .26); d = smin(d, tri2(p.xy, float2(-.74, -.08), float2(-.36, -.14), float2(-.76, -.46)) - .04, .06); ADD(puff(d, p.z + .06, .15, .16), 10)
      float3 s = p - float3(-.36, .34, .11); ADD(min(min(rod(s, float3(-.24, -.28, 0), float3(0, .30, 0), .062), rod(s, float3(.24, -.28, 0), float3(0, .30, 0), .062)), rod(s, float3(-.14, -.09, 0), float3(.14, -.09, 0), .052)), 12) }
    { float2 a = p.xy - float2(.38, -.32); float d = box2(a, float2(.60, .54), .26); d = smin(d, tri2(p.xy, float2(.36, -.78), float2(.74, -.74), float2(.80, -1.0)) - .04, .06); ADD(puff(d, p.z - .18, .15, .16), 11)
      float3 s = p - float3(.38, -.33, .35); float l = min(min(rod(s, float3(-.03, .37, 0), float3(.04, .29, 0), .050), rod(s, float3(-.35, .16, 0), float3(.35, .16, 0), .050)), min(min(rod(s, float3(.18, .16, 0), float3(.02, -.13, 0), .050), rod(s, float3(.02, -.13, 0), float3(-.33, -.34, 0), .050)), min(rod(s, float3(-.18, .16, 0), float3(-.02, -.13, 0), .050), rod(s, float3(-.02, -.13, 0), float3(.33, -.34, 0), .050)))); ADD(l, 12) }
""", dye("F0604A", "2FA39A", "FFF3DE")),
    # A satchel for school, red, with a yellow pocket
    "school": ("""
    float3 q = p + float3(0, .06, 0); { float b = box2(q.xy - float2(0, .84), float2(.24, .20), .18); ADD(max(length(float2(b, q.z)) - .065, .70 - q.y), 13) } for (int i = -1; i < 2; i += 2) ADD(puff(box2(q.xy - float2(.78 * i, -.38), float2(.18, .34), .16), q.z + .02, .14, .24), 12) float d = box2(q.xy, float2(.74, .90), .44); ADD(puff(d, q.z, .30, .38), 10) ADD(max(puff(d - .022, q.z - .01, .30, .40), .12 - q.y + .10 * q.x * q.x), 12)
    ADD(puff(box2(q.xy - float2(0, -.48), float2(.50, .32), .16), q.z - .36, .13, .12), 11) ADD(rod(q, float3(-.32, -.32, .475), float3(.32, -.32, .475), .030), 13) ADD(egg(q - float3(0, .10, .44), float3(.11, .13, .07)), 11)
""", dye("EB4F3C", "FFC02E", "C93B30", "7A4A34")),
    # A palette with six colors and a brush
    "drawing": ("""
    float2 a = p.xy - float2(-.06, 0); float d = length(a * float2(.92, 1.10)) - .90; d = max(d, .17 - length(a - float2(.34, -.40))); ADD(puff(d, p.z, .12, .11), 10) float2 v[5] = { float2(-.58, -.08), float2(-.40, .40), float2(.06, .54), float2(.50, .32), float2(-.34, -.48) }; for (int i = 0; i < 5; i++) ADD(egg(p - float3(v[i] + float2(-.06, 0), .12), float3(.175, .165, .10)), 11.0 + i)
    { float3 q = float3(rot(p.xy - float2(.36, .02), -.72), p.z - .30); ADD(length(float3(q.x, q.y - clamp(q.y, -.10, .92), q.z)) - .065, 16) ADD(cyl(q + float3(0, .20, 0), .092, .11, .03), 17) ADD(egg(q + float3(0, .46, 0), float3(.115, .23, .10)), 12) }
""", dye("E8B470", "F0533F", "3F9BEA", "FFC02E", "5DB563", "8E6FDB", "A85A2C", "C9D3DC")),
    # A frying pan with an egg
    "recipes": ("""
    float3 q = float3(rot(p.xy - float2(-.18, .16), .0), p.z); float r = length(q.xy); ADD(max(puff(r - .78, q.z, .12, .15), .69 - r - 10 * max(.02 - q.z, 0.0)), 10) ADD(puff(r - .77, q.z + .02, .05, .06), 11) { float a = atan2(q.y, q.x); float w = length(q.xy - float2(-.04, .02)) - .47 - .055 * sin(a * 3 + .8) - .035 * sin(a * 5); ADD(puff(w, q.z - .08, .14, .07), 12) ADD(egg(q - float3(-.08, .06, .14), float3(.215, .215, .135)), 13) }
    { float3 s = float3(rot(q.xy, .785), q.z - .02); s.y = -s.y; ADD(length(float3(s.x, s.y - clamp(s.y, .84, 1.36), s.z)) - .115, 14) ADD(length(float3(s.x, s.y - clamp(s.y, .74, .90), s.z)) - .125, 10) }
""", dye("5D6B86", "3F4A63", "FFF6E6", "FFB01E", "A8622F")),
    # A mug, teal, with cocoa and steam
    "coffee": ("""
    float3 q = p + float3(.12, .30, 0); ADD(max(cyl(q, .62, .56, .18), -cyl(q - float3(0, .22, 0), .50, .52, .10)), 10) ADD(cyl(q - float3(0, .40, 0), .53, .04, .02), 11) { float3 h_ = q - float3(.66, .02, 0); ADD(max(length(float2(length(h_.xy * float2(1, .90)) - .27, h_.z)) - .105, -(length(q.xz) - .56)), 10) } { float2 h2 = (q.xy - float2(-.06, -.20)) / .30; ADD(max(max(length(q.xz) - .655, heart2(h2) * .30), -q.z), 12) }
    for (int i = -1; i < 2; i++) ADD(steam(p - float3(-.12 + .30 * i, .66 + (i == 0 ? .10 : 0.0), 0), .20) - .018, 13)
""", dye("2FA39A", "7A4526", "FFF1D6", "FFE3B8")),
    # A ticket, orange, with a star
    "tickets": ("""
    for (int i = 0; i < 2; i++) { float2 s = rot(p.xy - (i ? float2(-.02, -.12) : float2(.05, .22)), i ? .12 : -.18); float d = box2(s, float2(.98, .48), .14); d = -smin(-d, length(float2(abs(s.x) - 1.0, s.y)) - .17, .05); ADD(puff(d, p.z - (i ? .13 : -.06), .10, .10), i ? 10.0 : 11.0) if (i) { ADD(puff(star2(s - float2(-.20, 0), .27, .5) - .045, p.z - .23, .08, .08), 12) for (int j = -1; j < 2; j++) ADD(egg(float3(s - float2(.48, .22 * j), p.z - .23), float3(.045, .065, .03)), 12) } }
""", dye("FF9430", "E8513F", "FFF1D0")),
    # A torch, red, its light is on
    "flashlight": ("""
    float3 q = float3(rot(p.xy, -.70), p.z + .0); float y = q.y; ADD(length(float3(q.x, y - clamp(y, -.78, .10), q.z)) - .235, 10) { float k = clamp((y - .02) / .42, 0.0, 1.0); ADD((max(length(q.xz) - mix(.24, .42, k * k * (3 - 2 * k)), max(-.02 - y, y - .56)) - .04) * .7, 12) ADD(cyl(q - float3(0, .58, 0), .475, .09, .08), 10) ADD(egg(q - float3(0, .62, 0), float3(.39, .16, .39)), 11) } ADD(egg(q - float3(0, -.22, .235), float3(.085, .15, .06)), 11)
    { float3 s = q - float3(0, .30, 0); for (int i = -1; i < 2; i++) { float2 v = rot(s.xy, i * .52); ADD(rod(float3(v, s.z), float3(0, .72, 0), float3(0, .88, 0), .068), 13) } }
""", dye("E9503B", "FFD04A", "FFE9C4", "FFB01E")),
    # A compass in brass
    "compass": ("""
    float3 q = p + float3(0, .10, 0); float r = length(q.xy); ADD(hoop(p - float3(0, .90, 0), .135, .060), 10) ADD(puff(r - .86, q.z, .20, .24), 10) ADD(puff(r - .68, q.z - .20, .07, .07), 11) for (int i = 0; i < 4; i++) { float a = i * 1.5708; ADD(egg(q - float3(sin(a) * .53, cos(a) * .53, .275), float3(.055, .055, .035)), 14) }
    { float2 c = rot(q.xy, .60); float w = (abs(c.x) - .17 * (1 - abs(c.y) / .50)) * .93; ADD(max(puff(w, q.z - .30, .06, .06), abs(c.y) - .50), c.y > 0 ? 12.0 : 13.0) } ADD(egg(q - float3(0, 0, .37), float3(.085, .085, .05)), 10)
""", dye("F2AC38", "FFF1D6", "EB4634", "3E7FC4", "C98A3A")),
    # A sheet between four corners, a red line runs over it
    "scanner": ("""
    ADD(puff(box2(p.xy, float2(.56, .72), .12), p.z, .10, .11), 10) for (int i = 0; i < 4; i++) if (i != 2) ADD(rod(p, float3(-.32, .44 - .27 * i, .11), float3(i == 3 ? .04 : .32, .44 - .27 * i, .11), .042), 11) { float2 a = abs(p.xy); float l = min(length(float2(a.x - clamp(a.x, .60, .80), a.y - .96)), length(float2(a.x - .88, a.y - clamp(a.y, .62, .88)))); float c = abs(length(max(a - float2(.80, .88), 0.0)) - .08); if (a.x > .80 && a.y > .88) l = min(l, c); ADD(length(float2(l, p.z)) - .088, 12) }
    ADD(rod(p, float3(-.92, -.09, .20), float3(.92, -.09, .20), .070), 13)
""", dye("FFF1D8", "C9A67E", "2FA39A", "F0463A")),
    # A golden padlock
    "passwords": ("""
    float3 q = p + float3(0, .30, 0); { float2 a = float2(abs(q.x), q.y - .42); float t = a.y > .30 ? abs(length(float2(a.x, a.y - .30)) - .43) : abs(a.x - .43); ADD(max(length(float2(t, q.z)) - .115, .30 - q.y), 11) } ADD(puff(box2(q.xy, float2(.78, .60), .28), q.z, .24, .34), 10) ADD(egg(q - float3(0, .08, .33), float3(.155, .155, .06)), 12) ADD(rod(q, float3(0, .02, .345), float3(0, -.22, .345), .070), 12)
""", dye("FFB92E", "A9B8C9", "7A4526")),
    # A green shield with a tick
    "security": ("""
    float d = shield(p.xy - float2(0, .06), 1.10); ADD(puff(d, p.z, .20, .22), 11) ADD(puff(d + .15, p.z - .17, .14, .13), 10) { float3 s = p - float3(0, -.02, .32); ADD(min(rod(s, float3(-.30, .02, 0), float3(-.08, -.22, 0), .090), rod(s, float3(-.08, -.22, 0), float3(.33, .27, 0), .090)), 11) }
""", dye("4DB56A", "FFF1D6")),
    # A small friendly robot
    "assistant": ("""
    float3 q = p - float3(0, .08, 0); ADD(box(q, float3(.80, .62, .52), .36), 10) ADD(puff(box2(q.xy - float2(0, -.02), float2(.60, .40), .28), q.z - .48, .10, .09), 11) ADD(egg(float3(abs(q.x) - .25, q.y - .04, q.z - .57), float3(.095, .13, .05)), 12) { float t = clamp(atan2(q.x, -(q.y - .0)), -.60, .60); ADD(length(float3(q.xy - float2(sin(t), -cos(t)) * .25, q.z - .57)) - .036, 12) }
    ADD(egg(float3(abs(q.x) - .84, q.yz), float3(.13, .22, .22)), 13) ADD(rod(q, float3(0, .58, 0), float3(0, .84, 0), .050), 11) ADD(egg(q - float3(0, .92, 0), float3(.135, .135, .135)), 13) ADD(box(p + float3(0, .82, 0), float3(.50, .16, .34), .15), 10)
""", dye("7CCFC0", "3E4F73", "FFF1CF", "FF9A3C")),
    # A magnifying glass with a wooden handle
    "search": ("""
    float3 q = p - float3(-.20, .22, 0); float r = length(q.xy); ADD(egg(q, float3(.58, .58, .16)), 11) ADD(length(float2(r - .60, q.z)) - .125, 10) ADD(egg(q - float3(-.24, .24, .14), float3(.13, .10, .04)), 13) { float3 s = float3(rot(q.xy, .785), q.z); s.y = -s.y; ADD(length(float3(s.x, s.y - clamp(s.y, .92, 1.32), s.z)) - .155, 12) ADD(length(float3(s.x, s.y - clamp(s.y, .72, .86), s.z)) - .115, 10) }
""", dye("FFB92E", "8AD0F0", "A85A2C", "FFFFF4")),
    # A box, and a green arrow that goes into it
    "downloads": ("""
    { float d = smin(box2(p.xy - float2(0, .52), float2(.19, .40), .08), tri2(p.xy, float2(-.36, .22), float2(.36, .22), float2(0, -.18)) - .09, .04); ADD(puff(d, p.z, .13, .16), 11) } float3 q = p + float3(0, .58, 0); { float b = max(box(q, float3(.86, .36, .52), .09), -box(q - float3(0, .20, 0), float3(.72, .36, .38), .05)); ADD(b, 10) }
    for (int i = -1; i < 2; i += 2) { float3 s = q - float3(.96 * i, .30, 0); s = float3(rot(s.xy, .55 * i), s.z); ADD(box(s, float3(.21, .055, .50), .05), 12) } ADD(box(q - float3(0, -.06, .52), float3(.22, .11, .03), .03), 13)
""", dye("D9964F", "4DB56A", "EDB878", "FFF0D2")),
    # A blue cloud with an arrow that rises
    "cloud": ("""
    ADD(puffs((p - float3(0, .02, 0)) / 1.08) * 1.02, 10) { float3 s = p - float3(-.12, -.04, .57); s.z += .10 * abs(s.y) ; ADD(min(min(rod(s, float3(0, -.24, 0), float3(0, .24, 0), .080), rod(s, float3(0, .24, 0), float3(-.19, .06, 0), .080)), rod(s, float3(0, .24, 0), float3(.19, .06, 0), .080)) * .9, 11) }
""", dye("6DB9F2", "FFF3DE")),
    # Two figures, coral and teal
    "people": ("""
    { float3 q = p - float3(.40, .10, -.22); ADD(egg(q - float3(0, .40, 0), float3(.29, .29, .28)), 11) float b = egg(q - float3(0, -.42, 0), float3(.44, .52, .34)); ADD(-smin(-b, q.y + .72, .10), 11) } { float3 q = p - float3(-.28, -.04, .20); ADD(egg(q - float3(0, .42, 0), float3(.34, .34, .32)), 10) float b = egg(q - float3(0, -.46, 0), float3(.54, .56, .40)); ADD(-smin(-b, q.y + .80, .10), 10) }
""", dye("F2694F", "2FA39A")),
    # A plant in a clay pot
    "plants": ("""
    { float3 q = p + float3(0, .62, 0); float k = clamp((q.y + .36) / .72, 0.0, 1.0); ADD((max(length(q.xz) - mix(.34, .46, k), abs(q.y) - .32) - .05) * .9, 10) ADD(cyl(q - float3(0, .34, 0), .57, .125, .10), 11) } ADD(rod(p, float3(0, -.34, 0), float3(0, .30, 0), .060), 13)
    { float3 q = p + float3(0, .20, 0); float3 a = float3(rot(q.xy, 0.0), q.z); (void) a; for (int i = 0; i < 3; i++) { float t = i == 0 ? 0.0 : (i == 1 ? .85 : -.85); float L = i == 0 ? .62 : .50; float3 s = float3(rot(q.xy - float2(0, i == 0 ? .28 : 0.0), t), q.z - (i ? .08 : 0.0)); ADD(egg(s - float3(0, L * .62, 0), float3(L * .40, L * .72, .13)) * .9, i == 0 ? 12.0 : 14.0) } }
""", dye("DE7A48", "F0905A", "6DBE4B", "4E9A3C", "4FAE4F")),
    # A moon that sleeps, and two stars
    "sleep": ("""
    float2 q = p.xy - float2(-.08, 0); float d = -smin(-(length(q) - .94), length(q - float2(.50, .28)) - .74, .10); ADD(puff(d, p.z, .24, .26), 10) { float2 e = q - float2(-.36, .10); float t = clamp(atan2(e.x, -e.y), -1.05, 1.05); ADD(length(float3(e - float2(sin(t), -cos(t)) * .13, p.z - .27)) - .034, 12) } { float2 e = q - float2(-.22, -.24); float t = clamp(atan2(e.x, -e.y), -.8, .9); ADD(length(float3(e - float2(sin(t), -cos(t)) * .10, p.z - .27)) - .030, 12) } ADD(egg(p - float3(-.62, -.12, .235), float3(.10, .07, .03)), 13)
    ADD(puff(star2(p.xy - float2(.46, .32), .24, .5) - .07, p.z, .12, .13), 11) ADD(puff(star2(p.xy - float2(.80, -.12), .12, .5) - .05, p.z, .08, .09), 11)
""", dye("FFC93F", "7FA8F0", "8A5A2C", "FF9A6B")),
    # A lotus on its leaf
    "calm": ("""
    ADD(egg(p - float3(0, -.62, 0), float3(1.02, .13, .72)), 12) { float3 q = p + float3(0, .58, 0); for (int i = 0; i < 7; i++) { int j = i < 3 ? (i - 1) : (i - 5); float a = i < 3 ? j * .52 : j * .60 + (j >= 0 && i > 2 ? 0.0 : 0.0); float z = i < 3 ? .24 : 0.0; float L = i < 3 ? .74 : 1.10 - .14 * abs(j); if (i > 2 && i == 6) { a = 0; L = 1.16; z = -.10; } else if (i > 2) { a = (i == 3 ? -.72 : (i == 4 ? .72 : -99.0)); if (i == 5) { a = 0; L = .60; z = .36; } else L = 1.02; }
      float3 s = float3(rot(q.xy, a), q.z - z); float b = egg(s - float3(0, L * .52, 0), float3(L * .27, L * .52, .15)); ADD(b * .9, i < 3 || i == 5 ? 11.0 : 10.0) } }
""", dye("F07FA8", "FFB3C7", "4FAE62", "FFC93F")),
    # A football, cream and blue
    "sports": ("""
    { float3 q = float3(rot(p.xy, .30), p.z); q = normalize(float3(q.x, rot(q.yz, .62))); float t0 = -2, t1 = -2, t2 = -2, t3 = -2; for (int i = 0; i < 12; i++) { float a = (i & 1) ? .5257 : -.5257, b = (i & 2) ? .8507 : -.8507; float3 v = i < 4 ? float3(0, a, b) : (i < 8 ? float3(b, 0, a) : float3(a, b, 0)); float k = dot(q, v); if (k > t0) { t3 = t2; t2 = t1; t1 = t0; t0 = k; } else if (k > t1) { t3 = t2; t2 = t1; t1 = k; } else if (k > t2) { t3 = t2; t2 = k; } else if (k > t3) t3 = k; }
      float e = t0 - t1 - .20; float seam = e > 0 ? e : min(-e, (t2 - t3) * .9); ADD((length(p) - .95 + .022 * smoothstep(.045, .0, seam)) * .8, e > 0 ? 11.0 : 10.0) }
""", dye("FFF1DA", "2458C8")),
    # A brown briefcase with yellow locks
    "work": ("""
    float3 q = p + float3(0, .16, 0); { float b = box2(q.xy - float2(0, .70), float2(.34, .24), .18); ADD(max(length(float2(b, q.z)) - .085, .58 - q.y), 11) } float d = box2(q.xy, float2(1.0, .66), .24); ADD(puff(d, q.z, .20, .32), 10) ADD(max(puff(d - .020, q.z, .20, .34), .02 - q.y + .12 * q.x * q.x), 11) for (int i = -1; i < 2; i += 2) ADD(puff(box2(q.xy - float2(.48 * i, .06), float2(.11, .16), .07), q.z - .34, .06, .05), 12)
""", dye("C77C3C", "9A5528", "FFC23D")),
    # A red box with a yellow ribbon
    "gifts": ("""
    ADD(box(p - float3(0, -.42, 0), float3(.74, .50, .58), .12), 10) ADD(box(p - float3(0, .12, 0), float3(.86, .17, .68), .11), 12) ADD(box(p - float3(0, -.42, 0), float3(.17, .515, .595), .08), 11) ADD(box(p - float3(0, .12, 0), float3(.18, .182, .692), .08), 11) ADD(box(p - float3(0, .12, 0), float3(.872, .182, .17), .08), 11)
    { float3 q = float3(abs(p.x), p.y - .34, p.z); float2 s = rot(q.xy - float2(.06, .04), .95); float l = length((s - float2(0, .36)) * float2(1.55, 1)) - .32; s = rot(q.xy - float2(.06, .04), -.0); float2 t = float2(q.x * .58 + q.y * -.0, 0); (void) t; float2 v = q.xy - float2(.34, .22); v = rot(v, .95); l = length(v * float2(1.6, 1)) - .30; ADD(length(float2(l, q.z)) * .75 - .080, 11) } ADD(egg(p - float3(0, .42, .02), float3(.16, .14, .16)), 11)
""", dye("EB4F3C", "FFC23D", "F0705A")),
    # A clipboard with green ticks
    "tasks": ("""
    float3 q = p + float3(0, .06, 0); ADD(puff(box2(q.xy, float2(.78, .92), .20), q.z, .13, .14), 10) ADD(puff(box2(q.xy - float2(0, -.06), float2(.62, .74), .10), q.z - .12, .05, .05), 11) ADD(puff(box2(q.xy - float2(0, .84), float2(.34, .15), .12), q.z - .13, .10, .11), 12) ADD(hoop(q - float3(0, 1.0, .12), .10, .055), 12)
    for (int i = 0; i < 3; i++) { float y = .40 - .40 * i; ADD(egg(q - float3(-.36, y, .18), float3(.135, .135, .05)), i < 2 ? 13.0 : 14.0) if (i < 2) { float3 s = q - float3(-.36, y, .235); ADD(min(rod(s, float3(-.055, 0, 0), float3(-.015, -.045, 0), .026), rod(s, float3(-.015, -.045, 0), float3(.065, .05, 0), .026)), 11) } ADD(rod(q, float3(-.06, y, .175), float3(.42, y, .175), .045), 14) }
""", dye("B56F38", "FFF3DE", "8FA9C4", "4DB56A", "DDBB90")),
    # Three figures at a round table
    "meetings": ("""
    for (int i = 0; i < 3; i++) { float3 q = p - (i == 0 ? float3(0, .34, -.52) : float3(i == 1 ? -.70 : .70, .12, -.12)); float k = i == 0 ? 1.0 : .96; q = q / k; ADD(egg(q - float3(0, .32, 0), float3(.225, .225, .22)) * k, 12.0 + i) float b = egg(q - float3(0, -.30, 0), float3(.31, .42, .28)); ADD(-smin(-b, q.y + .62, .08) * k, 12.0 + i) }
    ADD(cyl(p + float3(0, .36, -.20), .84, .095, .09), 10) ADD(cyl(p + float3(0, .66, -.20), .16, .26, .05), 11) ADD(cyl(p + float3(0, .92, -.20), .46, .08, .07), 11) ADD(box(p - float3(-.16, -.25, .52), float3(.18, .022, .13), .02), 15) ADD(cyl(p - float3(.30, -.20, .44), .095, .085, .04), 15)
""", dye("D9924A", "A8622F", "3F9BEA", "F2694F", "4DB56A", "FFF1D6")),
}
