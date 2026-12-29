"""The new look, twenty more: real things with material and light, each for one app.
A thing: (shape, look of its own ids from 70 on)."""
from newten import STUFF as BASE

MORE = """
static Look four_(int k, float3 p, float3 n) { Look m = shiny(0x808080);
    if (k == 70) { m = dull(p * 2, 0x0F6E66); m.col *= .78 + .22 * abs(sin(p.x * 95)) + .22 * abs(sin(p.y * 95)); }   // woven canvas
    else if (k == 71) m = shiny(0xE8E4DA, .08);                   // white enamel
    else if (k == 72) m = shiny(0xB0140C, .06);                   // red enamel
    else if (k == 73) m = dull(p * 3, 0x86080F);                  // red velvet
    else if (k == 74) { m = dull(p * 2, 0x0A4A38); m.col *= .75 + .50 * smoothstep(-1.0, 1.0, sin(p.x * 26)); }   // green curtain
    else if (k == 75) m = dull(p * 2, 0x4A220C);                  // chocolate sponge
    else if (k == 76) m = dull(p, 0xF2E3BE);                      // cream
    else if (k == 77) { m = shiny(0xA80C08, .25); m.glow = float3(.30, .05, .01) * smoothstep(.75, .0, length(p.xy - float2(0, .02))); }   // red lantern paper
    else if (k == 78) m = shiny(0xD9C89A, .10);                   // cream enamel
    else if (k == 79) { m = shiny(0x2F7A62, .22); m.col *= .72 + .55 * noise(p * 60); }                   // sea green
    else if (k == 80) { float a = step(.5, fract(atan2(p.x, p.z) * 7 + floor(p.y * 11) * .5)); m = dull(p * 4, 0xB07C34); m.col *= .66 + .50 * a; m.coat = .4; m.coatrough = .25; }   // wicker
    else if (k == 81) { m = dull(p * 3, 0x6B4428); m.col *= .88 + .12 * sin((p.x + p.y) * 70) + .12 * noise(p * 14); }   // tweed
    else if (k == 82) m = dull(p * 2, 0x2E7D25);                  // leaves
    else if (k == 83) m = shiny(0xD85A0A, .22);                   // carrot
    else if (k == 84) m = shiny(0xB81810, .10);                   // tomato
    else if (k == 85) { m = shiny(0xFFD98A); m.glow = float3(1.3, .95, .45); }   // lit glass
    else if (k == 86) { m = steel(lin(0xAEB3BD), .20); m.col *= .80 + .40 * noise(float3(p.x * 5, p.y * 90, p.z * 5)); m.glow = room(n, .22); }   // silver
    else if (k == 87) m = shiny(0x1A4FB0, .12);                   // blue board
    else if (k == 88) { m = shiny(0x4A0604, .01); m.glow = float3(.20) * smoothstep(.05, .0, abs(fract((p.x + p.y) * .9) - .5) - .05); }   // liquid in the tray
    else if (k == 89) { m = dull(p, 0xEDE6D4); float2 q = rot(p.xy - float2(.10, .18), .22) / float2(.36, .27); if (abs(q.x) < 1 && abs(q.y) < 1) m.col = view_(0, q); m.coat = .7; m.coatrough = .1; }   // the print
    else if (k == 94) m = dull(p, 0xE8A80E);                      // plain yellow
    else if (k == 92) { m = dull(p * 3, 0x55585E); m.col *= .60 + .80 * noise(p * 26); }   // stone
    else if (k == 93) { m = dull(p * 3, 0x3E2414); }   // lapel
    else if (k == 90) { m = shiny(0xE6DCEC, .05); m.glow = room(n, .16); }   // pearl
    m.glow += float3(.13, .17, .25) * pow(1 - clamp(abs(n.z), 0.0, 1.0), 2.5);
    return m; }
"""

STUFF = BASE.replace("static Look stuff(float id", MORE + "\nstatic Look stuff(float id", 1).replace(
    "int k = int(id + .5);\n    if (k == 10)", "int k = int(id + .5);\n    if (k >= 70) return four_(k, p, n);\n    if (k == 10)", 1)

TILT = "float3 q = p; { float2 a = rot(q.yz, %s); q = float3(q.x, a.x, a.y); a = rot(q.xz, %s); q = float3(a.x, q.y, a.y); }\n"

THINGS = {
    "chair": (TILT % (".14", ".40") + """
    q.z += .42;
    for (int i = 0; i < 2; i++) { float z = i == 0 ? .34 : -.34; ADD(bar_(q, float3(-.56, -.92, z), float3(.52, -.08, z), .062, .062), 18) ADD(bar_(q, float3(.56, -.92, z), float3(-.52, -.08, z), .062, .062), 18)
      ADD(bar_(q, float3(-.56, -.10, z), float3(-.56, .88, z), .062, .062), 18) ADD(bar_(q, float3(.56, -.10, z), float3(.56, .30, z), .060, .060), 18) }
    for (int i = 0; i < 2; i++) { float x = i == 0 ? -.56 : .56; ADD(box(q - float3(x, .30, .02), float3(.075, .050, .46), .035), 11) ADD(bar_(q, float3(x, -.08, .34), float3(x, .28, .36), .055, .055), 18) }
    ADD(box(q - float3(0, -.08, 0), float3(.55, .050, .37), .03), 70) ADD(box(q - float3(0, .66, -.34), float3(.60, .20, .050), .035), 70)
""", ""),
    "flags": ("""
    for (int i = 0; i < 2; i++) { float side = i == 0 ? -1.0 : 1.0; float3 q = p - float3(0, -.12, side * .09 - .22); q.xy = rot(q.xy, i == 0 ? .50 : -.50);
      ADD(bar_(q, float3(0, -.92, 0), float3(0, .90, 0), .050, .050), 18) ADD(length(q - float3(0, .94, 0)) - .085, 13)
      float3 f = q - float3(side * .42, .52, .04 * sin(q.x * 9)); float d = box(f - float3(0, 0, .07), float3(.38, .30, .026), .014) * .8;
      if (i == 0) { ADD(max(d, -(abs(f.x) + abs(f.y) - .22)), 72) ADD(max(d, abs(f.x) + abs(f.y) - .22), 71) } else { ADD(max(d, -(f.x * .79 + f.y)), 14) ADD(max(d, f.x * .79 + f.y), 94) } }
""", ""),
    "lighthouse": ("""
    float3 q = p; { float2 a = rot(q.yz, .14); q = float3(q.x, a.x, a.y); }
    { float d = egg(q - float3(0, -.86, 0), float3(.60, .20, .46)); d = smin(d, egg(q - float3(-.46, -.82, .12), float3(.28, .20, .26)), .04); d = smin(d, egg(q - float3(.48, -.86, .08), float3(.30, .16, .26)), .04); ADD((d + .060 * noise(q * 9)) * .5, 92) }
    { float t = clamp((q.y + .80) / 1.18, 0.0, 1.0); float d = max(length(q.xz) - mix(.40, .25, t), abs(q.y + .21) - .59) * .9; float band = step(.5, fract((q.y + .80) * 2.1)); if (band > .5) { ADD(d, 72) } else { ADD(d, 71) } }
    ADD(box(q - float3(0, -.66, .39), float3(.085, .13, .03), .05), 11)
    ADD(cyl(q - float3(0, .43, 0), .36, .045, .02), 14) ADD(cyl(q - float3(0, .60, 0), .19, .13, .02), 85) ADD(ringy(q - float3(0, .53, 0), .32, .020), 14)
    for (int i = 0; i < 8; i++) { float a = .7854 * float(i) + .39; ADD(bar_(q, float3(.32 * sin(a), .44, .32 * cos(a)), float3(.32 * sin(a), .53, .32 * cos(a)), .016, .016), 14) }
    ADD(max(egg(q - float3(0, .72, 0), float3(.27, .22, .27)), .72 - q.y), 72) ADD(length(q - float3(0, .97, 0)) - .060, 13)
""", ""),
    "curtain": ("""
    float3 q = p; float fold = .060 * sin(q.x * 15);
    { float ax = abs(q.x); float inner = .16 + .40 * smoothstep(-.45, .75, -q.y) - .22 * smoothstep(-.45, -.95, q.y); float d = max(max(inner - ax, ax - .92), abs(q.y + .08) - .78); ADD(max(d, abs(q.z - fold) - .055) * .45, 74) }
    ADD(box(q - float3(0, .76, .06), float3(1.00, .15, .12), .07), 74) ADD(cyl(float3(q.y - .93, q.x, q.z - .06), .050, 1.04, .02), 13) ADD(length(float3(abs(q.x) - 1.06, q.y - .93, q.z - .06)) - .085, 13)
    ADD(box(float3(abs(q.x) - .66, q.y + .34, q.z - .02), float3(.20, .055, .13), .045), 13)
    ADD(box(q - float3(0, -.90, .05), float3(1.02, .060, .42), .03), 11) ADD(egg(q - float3(0, -.82, .24), float3(.42, .030, .20)), 85)
""", ""),
    "shoe": (TILT % (".20", ".34") + """
    q.z += .42;
    { float lift = .20 * smoothstep(.20, 1.0, q.x); float2 o = float2(q.x, q.y - lift);
      ADD(push(box2(o - float2(0, -.43), float2(.95, .11), .10), q.z, .32, .07) * .75, 10)
      ADD(push(max(box2(o - float2(0, -.56), float2(.92, .050), .045), -(abs(fract(q.x * 5.5) - .5) - .12) * .10), q.z, .31, .02) * .6, 94) }
    { float ankle = egg(q - float3(-.56, -.04, 0), float3(.37, .40, .29)); float mid_ = bar_(q, float3(-.45, -.14, 0), float3(.38, -.24, 0), .27, .20); float toe = egg(q - float3(.56, -.16, 0), float3(.40, .19, .29));
      float up = smin(smin(ankle, mid_, .18), toe, .14); float open_ = egg(q - float3(-.60, .40, 0), float3(.27, .25, .22)); up = max(max(up, -open_), -(q.y + .36 - .20 * smoothstep(.20, 1.0, q.x))); ADD(up * .8, 70)
      ADD(ringy(q - float3(-.60, .27, 0), .215, .045) * .9, 71) }
    ADD(bar_(q, float3(-.34, .22, .02), float3(-.06, .00, .08), .11, .10), 71)
    for (int i = 0; i < 3; i++) { float t = float(i); float3 c = float3(-.28 + .21 * t, .12 - .10 * t, .28); ADD(bar_(q, c + float3(-.05, -.09, 0), c + float3(.15, .09, -.03), .032, .032), 71) ADD(bar_(q, c + float3(-.05, .09, -.03), c + float3(.15, -.09, 0), .032, .032), 71) }
    ADD(bar_(q, float3(-.34, .14, .27), float3(-.52, .02, .33), .030, .030), 71) ADD(bar_(q, float3(-.34, .14, .27), float3(-.30, -.08, .34), .030, .030), 71)
""", ""),
    "dummy": (TILT % (".10", ".30") + """
    q.z += .42;
    { float t = smoothstep(-.35, .40, q.y); float wide = .34 + .20 * t; float d = max(length(q.xz * float2(1.0 / wide, 1.0 / .28)) - 1, 0.0) * .26 + min(length(q.xz * float2(1.0 / wide, 1.0 / .28)) - 1, 0.0) * .26; float torso = both(d, abs(q.y - .16) - .50, .14);
      ADD(torso * .85, 81)
      float v = max(abs(q.x) - (q.y + .10) * .26, -q.z + .10); ADD(max(both(d - .012, abs(q.y - .16) - .49, .14), v) * .8, 10) }
    for (int i = 0; i < 2; i++) { float side = i == 0 ? -1.0 : 1.0; ADD(bar_(q, float3(side * .26, .56, .24), float3(side * .02, -.08, .33), .055, .030), 93) }
    for (int i = 0; i < 2; i++) { float side = i == 0 ? -1.0 : 1.0; float3 top = float3(side * .14, .68, .15), mid = float3(side * .34, .30, .30), end_ = float3(side * .30, -.34, .32); ADD(bar_(q, top, mid, .040, .040), 33) ADD(bar_(q, mid, end_, .040, .040), 33) ADD(box(q - end_ - float3(0, -.04, 0), float3(.050, .035, .030), .01), 13) }
    ADD(ringy(q - float3(0, .68, 0), .21, .034), 33)
    ADD(length(q - float3(0, -.14, .31)) - .046, 13) ADD(length(q - float3(0, -.29, .29)) - .046, 13)
    ADD(cyl(q - float3(0, .74, 0), .13, .09, .03), 18) ADD(length(q - float3(0, .88, 0)) - .095, 13)
    ADD(cyl(q - float3(0, -.54, 0), .055, .22, .01), 18) for (int i = 0; i < 3; i++) { float a = 2.094 * float(i) + .3; ADD(bar_(q, float3(0, -.66, 0), float3(.50 * sin(a), -.93, .42 * cos(a)), .065, .050), 18) }
""", ""),
    "darkroom": (TILT % (".62", ".12") + """
    q.z += .20;
    { float3 s = q - float3(0, -.40, 0); float outer = box(s, float3(.92, .17, .68), .08); float inner = box(s - float3(0, .12, 0), float3(.82, .17, .58), .06); ADD(max(outer, -inner), 71) ADD(box(s - float3(0, -.06, 0), float3(.82, .045, .58), .02), 88) }
    { float3 s = q - float3(.10, .14, .06); s.xy = rot(s.xy, .22); float bend = .08 * s.x * s.x; ADD(box(float3(s.x, s.y, s.z + bend), float3(.45, .36, .014), .008) * .8, 89) }
    { float3 tip = float3(.46, .42, .14), end_ = float3(1.06, .96, .22); ADD(bar_(q, tip + float3(0, 0, .05), end_, .040, .048), 86) ADD(bar_(q, tip + float3(0, -.02, -.08), end_, .040, .048), 86) ADD(length(q - end_) - .085, 14) ADD(length(q - tip - float3(0, 0, .05)) - .062, 14) }
""", ""),
    "cupcake": (TILT % (".30", "0.0") + """
    { float t = clamp((q.y + .80) / .70, 0.0, 1.0); float a = atan2(q.x, q.z); float r = mix(.44, .62, t) + .022 * sin(a * 26); ADD(max(length(q.xz) - r, abs(q.y + .45) - .35) * .7, 72) }
    ADD(egg(q - float3(0, -.10, 0), float3(.66, .22, .66)), 75)
    ADD(egg(q - float3(0, .06, 0), float3(.56, .20, .56)), 76) ADD(egg(q - float3(.02, .24, 0), float3(.42, .18, .42)), 76) ADD(egg(q - float3(-.01, .40, 0), float3(.27, .16, .27)), 76) ADD(egg(q - float3(.02, .51, 0), float3(.12, .11, .12)), 76)
    ADD(cyl(q - float3(0, .70, 0), .055, .17, .02), 33) ADD(egg(q - float3(0, .99, 0), float3(.065, .12, .065)), 24)
""", ""),
    "parcel": (TILT % (".42", ".52") + """
    ADD(box(q - float3(0, -.20, 0), float3(.68, .46, .52), .07), 30)
    { float3 s = q - float3(0, -.20, 0); float d = box(s, float3(.70, .48, .54), .07); ADD(both(d, abs(s.x - .03) - .030, .012), 35) ADD(both(d, abs(s.z - .02) - .030, .012), 35) }
    ADD(length(q - float3(.03, .30, .02)) - .085, 35)
    ADD(hoop(q - float3(-.14, .40, .02), .13, .030), 35) ADD(hoop(q - float3(.21, .39, .02), .12, .030), 35)
    ADD(bar_(q, float3(.03, .31, .02), float3(-.20, .29, .34), .030, .026), 35) ADD(bar_(q, float3(.03, .31, .02), float3(.30, .29, .28), .030, .026), 35)
""", ""),
    "lantern": ("""
    float3 c = p - float3(0, .02, 0);
    { float a = atan2(c.x, c.z); float rib = .022 * abs(sin(c.y * 24)); float d = egg(c, float3(.80, .64, .80)) + rib; ADD(both(d, abs(c.y) - .56, .03) * .7, 77) }
    ADD(cyl(c - float3(0, .62, 0), .38, .085, .03), 13) ADD(cyl(c - float3(0, -.62, 0), .34, .075, .03), 13)
    ADD(hoop(c - float3(0, .80, 0), .13, .028), 13)
    ADD(length(c - float3(0, -.74, 0)) - .065, 13) for (int i = 0; i < 5; i++) { float x = -.10 + .05 * float(i); ADD(bar_(c, float3(x * .5, -.76, .02), float3(x * 1.3, -1.04, .02), .024, .018), 26) }
""", ""),
    "fan": ("""
    float3 q = p - float3(0, -.56, 0); float r = length(q.xy); float a = atan2(q.x, q.y);
    { float leaf = max(max(r - 1.40, .55 - r), (abs(a) - 1.20) * r); float z = .070 * (abs(fract(a * 4.6) - .5) - .25); ADD(max(leaf, abs(q.z - z) - .022) * .7, 10)
      ADD(max(max(max(r - 1.22, 1.00 - r), (abs(a) - 1.20) * r), abs(q.z - z) - .030) * .7, 70) }
    for (int i = 0; i < 9; i++) { float t = -1.20 + .30 * float(i); ADD(bar_(q, float3(0, 0, .05), float3(1.02 * sin(t), 1.02 * cos(t), .05), .030, .018), 11) }
    ADD(bar_(q, float3(0, 0, .09), float3(1.44 * sin(1.22), 1.44 * cos(1.22), .06), .065, .045), 11) ADD(bar_(q, float3(0, 0, .09), float3(-1.44 * sin(1.22), 1.44 * cos(1.22), .06), .065, .045), 11)
    ADD(length(q - float3(0, 0, .12)) - .075, 13)
    ADD(bar_(q, float3(0, -.02, .10), float3(.12, -.30, .10), .018, .018), 72) ADD(egg(q - float3(.13, -.38, .10), float3(.070, .11, .070)), 72)
""", ""),
    "helmet": (TILT % (".10", ".55") + """
    { float shell = egg(q - float3(0, .08, 0), float3(.82, .76, .74)); float face = box(q - float3(.66, -.14, 0), float3(.50, .36, .90), .20); float d = max(max(shell, -face), -(q.y + .46)); ADD(d * .8, 78)
      ADD(both(egg(q - float3(0, .08, 0), float3(.835, .775, .755)), abs(q.z) - .10, .015) * .8, 11) }
    { float visor = egg(q - float3(.06, .08, 0), float3(.86, .72, .76)); float cut = box(q - float3(.70, -.06, 0), float3(.40, .24, .90), .12); ADD(max(max(visor, -egg(q - float3(.06, .08, 0), float3(.82, .68, .72))), cut) * .8, 20) }
    ADD(length(float3(q.x - .20, q.y - .10, abs(q.z) - .74)) - .085, 86)
    ADD(both(length(float2(length(q.xy - float2(.02, -.06)) - .66, q.z - .40)) - .050, q.y + .30, .02), 11)
""", ""),
    "opera": (TILT % (".34", ".30") + """
    q.z += .20;
    for (int i = 0; i < 2; i++) { float side = i == 0 ? -.44 : .44; float3 s = q - float3(side, .08, 0); float3 b = float3(s.x, s.z, s.y);
      ADD(cyl(float3(s.x, s.z - .14, s.y), .36, .20, .03), 90) ADD(cyl(float3(s.x, s.z + .20, s.y), .27, .17, .02), 90)
      ADD(cyl(float3(s.x, s.z - .37, s.y), .39, .055, .02), 13) ADD(cyl(float3(s.x, s.z + .05, s.y), .375, .030, .01), 13) ADD(cyl(float3(s.x, s.z + .40, s.y), .235, .05, .015), 13)
      ADD(cyl(float3(s.x, s.z - .428, s.y), .31, .012, .008), 20) }
    ADD(bar_(q, float3(-.20, .30, .08), float3(.20, .30, .08), .055, .055), 13) ADD(bar_(q, float3(-.20, -.02, -.10), float3(.20, -.02, -.10), .055, .055), 13) ADD(cyl(float3(q.x, q.z + .02, q.y - .30), .11, .10, .02), 13)
    ADD(bar_(q, float3(.60, -.20, 0), float3(.82, -.90, .10), .065, .075), 13)
""", ""),
    "mirror": (TILT % (".10", ".32") + """
    q.z += .20;
    { float3 s = q - float3(-.12, .24, 0); float e = length(s.xy / float2(.56, .68)) - 1; float d = e * .60; ADD(push(d, s.z, .050, .02) * .9, 11) ADD(push(d + .085, s.z - .050, .012, .006) * .9, 20) ADD((length(float2(d + .02, s.z - .045)) - .050) * .8, 86)
      ADD(length(float3(abs(s.x) - .64, s.y, s.z)) - .085, 86) ADD(bar_(float3(abs(s.x), s.y, s.z), float3(.66, 0, 0), float3(.62, -.80, -.02), .050, .056), 86) }
    ADD(cyl(q - float3(-.12, -.78, 0), .46, .075, .045), 11) ADD(bar_(float3(abs(q.x + .12), q.y, q.z), float3(.62, -.54, -.02), float3(.20, -.74, 0), .048, .048), 86)
    ADD(bar_(q, float3(.36, -.80, .44), float3(.92, -.34, .36), .075, .058), 11) ADD(bar_(q, float3(.92, -.34, .36), float3(1.02, -.26, .35), .085, .085), 86) ADD(egg(q - float3(1.14, -.16, .34), float3(.14, .17, .12)), 15)
""", ""),
    "tiffin": (TILT % (".28", "0.0") + """
    for (int i = 0; i < 3; i++) { float y = -.66 + .37 * float(i); ADD(cyl(q - float3(0, y, 0), .60, .175, .06), 86) ADD(ringy(q - float3(0, y + .15, 0), .60, .028), 70) }
    ADD(max(egg(q - float3(0, .24, 0), float3(.60, .17, .60)), .24 - q.y), 86) ADD(length(q - float3(0, .44, 0)) - .085, 70)
    { float3 s = float3(abs(q.x), q.y, q.z); ADD(bar_(s, float3(.68, -.86, 0), float3(.68, .46, 0), .045, .045), 13) ADD(bar_(s, float3(.68, .46, 0), float3(.30, .80, 0), .045, .045), 13) }
    ADD(bar_(q, float3(-.30, .80, 0), float3(.30, .80, 0), .075, .075), 18)
""", ""),
    "typewriter": (TILT % (".55", ".10") + """
    ADD(box(q - float3(0, -.40, 0), float3(.92, .20, .56), .12), 79) ADD(box(q - float3(0, -.14, -.28), float3(.80, .20, .24), .12), 79)
    ADD(cyl(float3(q.y - .18, q.x, q.z + .36), .12, .86, .02), 14) ADD(cyl(float3(q.y - .18, q.x, q.z + .36), .16, .05, .02) , 86) ADD(cyl(float3(q.y - .18, abs(q.x) - .94, q.z + .36), .15, .07, .03), 86)
    ADD(box(q - float3(0, .56, -.40), float3(.48, .40, .012), .006), 10) for (int i = 0; i < 3; i++) { ADD(box(q - float3(-.05, .76 - .16 * float(i), -.385), float3(.30 - .05 * float(i), .022, .006), .004), 14) }
    for (int j = 0; j < 3; j++) { for (int i = 0; i < 7; i++) { float x = -.63 + .20 * float(i) + .05 * float(j); float3 c = float3(x, -.12 - .085 * float(j), .10 + .17 * float(j)); ADD(cyl(q - c, .078, .030, .015), 71) ADD(cyl(q - c + float3(0, .05, 0), .026, .040, .01), 86) } }
    ADD(box(q - float3(0, -.20, .58), float3(.34, .030, .045), .025), 71)
""", ""),
    "signpost": (TILT % (".08", "0.0") + """
    q.z += .20;
    ADD(bar_(q, float3(0, -.86, -.10), float3(0, .90, -.10), .085, .075), 11) ADD(length(q - float3(0, .96, -.10)) - .11, 13)
    for (int i = 0; i < 3; i++) { float y = .62 - .42 * float(i); float side = i == 1 ? -1.0 : 1.0; float3 s = q - float3(side * .30, y, 0); s.xy = rot(s.xy, i == 2 ? .08 : -.05); float x = s.x * side;
      float d = max(box2(float2(x, s.y), float2(.56, .16), .03), (x - .34) * .59 + abs(s.y) * .81 - .13 * .81); if (i == 1) { ADD(push(d, s.z, .050, .018), 71) } else { ADD(push(d, s.z, .050, .018), 87) }
      ADD(push(box2(float2(x + .08, s.y), float2(.30, .022), .02), s.z - .055, .008, .004), i == 1 ? 87 : 71) }
    ADD(egg(q - float3(0, -.90, -.05), float3(.56, .13, .42)), 82) ADD(length(q - float3(-.30, -.82, .20)) - .09, 36) ADD(length(q - float3(.34, -.84, .14)) - .07, 36)
""", ""),
    "basket": (TILT % (".34", "0.0") + """
    { float t = clamp((q.y + .78) / .80, 0.0, 1.0); float r = mix(.60, .84, t); float weave = .022 * sin(atan2(q.x, q.z) * 26 + 3.1416 * floor(q.y * 11)) * abs(sin(q.y * 34.56)); float d = max(length(q.xz * float2(1.0, 1.30)) - r - weave, abs(q.y + .38) - .40) * .55; float inside = max(length(q.xz * float2(1.0, 1.30)) - r + .09, -(q.y + .60)); ADD(max(d, -inside), 80) }
    ADD(ringy(float3(q.x, q.y - .03, q.z * 1.30), .84, .070) * .75, 80)
    ADD(both(abs(length(q.xy - float2(0, .02)) - .72) - .055, abs(q.z) - .065, .03) + max(-(q.y - .02), 0.0), 18)
    { float3 s = q - float3(.28, .16, -.04); s.xy = rot(s.xy, -.70); float slash = max(abs(fract((s.x + s.z * .5) * 3.4) - .5) * .29 - .022, .10 - s.y); ADD(max(egg(s, float3(.52, .18, .20)), -slash) * .7, 23) }
    for (int i = 0; i < 2; i++) { float3 c = i == 0 ? float3(-.38, .10, .14) : float3(-.04, .02, .30); float r = i == 0 ? .23 : .19; ADD(max(length(q - c) - r, -(length(q - c - float3(0, r + .04, 0)) - .09)) * .9, 84) ADD(bar_(q, c + float3(0, r - .07, 0), c + float3(.04, r + .09, 0), .022, .018), 11) ADD(egg(q - c - float3(.11, r + .04, 0), float3(.10, .040, .06)), 82) }
""", ""),
    "crate": (TILT % (".28", ".34") + """
    ADD(box(q - float3(0, -.74, 0), float3(.82, .05, .52), .02), 18)
    for (int j = 0; j < 3; j++) { float y = -.60 + .23 * float(j); ADD(box(float3(q.x, q.y - y, abs(q.z) - .52), float3(.82, .085, .035), .015), 18) ADD(box(float3(abs(q.x) - .82, q.y - y, q.z), float3(.035, .085, .50), .015), 18) }
    ADD(box(float3(abs(q.x) - .76, q.y + .40, abs(q.z) - .56), float3(.065, .40, .030), .015), 11)
    for (int i = 0; i < 3; i++) { float x = -.56 + .17 * float(i); float3 top = float3(x - .06, .34 + .05 * float(i), .10); ADD(bar_(q, float3(x + .08, -.46, .06), top, .020, .115), 83) for (int l = -1; l < 2; l++) { ADD(bar_(q, top, top + float3(.12 * float(l) - .03, .34, .02 * float(l)), .045, .020), 82) } }
    ADD(length(q - float3(.22, -.04, .18)) - .24, 84) ADD(length(q - float3(.54, -.08, -.12)) - .23, 84) ADD(length(q - float3(.55, .00, .26)) - .17, 84)
    ADD(egg(q - float3(.12, .08, -.24), float3(.28, .34, .24)), 82) ADD(cyl(q - float3(.22, .22, .18), .022, .06, .01), 82)
""", ""),
    "seat": (TILT % (".16", ".46") + """
    q.z += .20;
    ADD(box(q - float3(0, .34, -.34), float3(.60, .56, .15), .15), 73) ADD(box(q - float3(0, -.30, .10), float3(.60, .13, .42), .11), 73)
    ADD(box(q - float3(0, .34, -.45), float3(.66, .63, .09), .12), 11)
    { float3 s = float3(abs(q.x) - .76, q.y, q.z); ADD(box(s - float3(0, -.04, .06), float3(.115, .085, .52), .06), 11) ADD(box(s - float3(0, -.46, -.02), float3(.075, .40, .34), .04), 14) ADD(box(s - float3(0, -.88, .02), float3(.14, .050, .44), .03), 13) ADD(length(s - float3(0, -.04, .59)) - .095, 13) }
""", ""),
}
