"""The new look, twenty more: real things with material and light, each for one app.
A thing: (shape, look). Materials are those of the batches before; no shape writes to a part of a point."""
from newfive import STUFF

THINGS = {
    "wateringcan": ("""
    float3 q = turny(turnx(p, .18), .30);
    ADD(cyl(q - float3(-.16, -.38, 0), .50, .42, .10), 79) ADD(ringy(q - float3(-.16, .04, 0), .48, .040), 13) ADD(ringy(q - float3(-.16, -.74, 0), .49, .040), 13)
    ADD(bar_(q, float3(.22, -.54, .06), float3(.86, .22, .10), .14, .085), 79) ADD(egg(turnz(q - float3(.92, .30, .10), -.72), float3(.21, .095, .19)), 13)
    { float3 g = q - float3(-.60, -.30, 0); ADD(max(both(abs(length(g.xy) - .33) - .070, abs(g.z) - .065, .03), g.x - .05) * .9, 79) }
    ADD(bar_(q, float3(-.16, .02, .08), float3(-.14, .50, .10), .050, .040), 82) ADD(egg(turnz(q - float3(-.38, .56, .10), -.55), float3(.25, .10, .13)), 108) ADD(egg(turnz(q - float3(.10, .64, .10), .65), float3(.27, .11, .13)), 82)
    ADD(cyl(q - float3(-.16, .05, 0), .40, .030, .012), 102)
""", ""),
    "counterbell": ("""
    float3 q = turny(turnx(p, .30), .20);
    ADD(cyl(q - float3(0, -.62, 0), .90, .14, .07), 11) ADD(cyl(q - float3(0, -.42, 0), .76, .070, .03), 14)
    { float3 d = q - float3(0, -.36, 0); ADD(max(egg(d, float3(.72, .68, .72)), -d.y) * .85, 13) }
    ADD(cyl(q - float3(0, .36, 0), .085, .12, .02), 86) ADD(egg(q - float3(0, .54, 0), float3(.22, .11, .22)), 13)
""", ""),
    "toolbox": ("""
    float3 q = turny(turnx(p, .26), .34);
    { float outer = box(q - float3(0, -.42, 0), float3(.86, .34, .42), .06); float inner = box(q - float3(0, -.20, 0), float3(.76, .32, .34), .03); ADD(max(outer, -inner), 72) }
    ADD(box(q - float3(0, -.42, .43), float3(.14, .10, .030), .02), 86)
    for (int i = 0; i < 2; i++) { float x = i == 0 ? -.82 : .82; ADD(bar_(q, float3(x, -.14, .22), float3(x, .66, .10), .070, .070), 86) } ADD(bar_(q, float3(-.82, .66, .10), float3(.82, .66, .10), .095, .095), 14)
    ADD(box(q - float3(-.24, -.04, .06), float3(.44, .11, .24), .04), 86)
    ADD(bar_(q, float3(-.52, -.10, .12), float3(-.36, .34, .14), .075, .075), 104) ADD(bar_(q, float3(-.36, .34, .14), float3(-.28, .56, .16), .040, .040), 86)
    ADD(bar_(q, float3(.36, -.16, .10), float3(.40, .34, .14), .080, .080), 18) ADD(box(turnz(q - float3(.42, .40, .14), -.10), float3(.25, .12, .11), .04), 86)
""", ""),
    "scroll": ("""
    float3 q = turny(turnx(p, .26), .16);
    ADD(box(q - float3(0, -.02, -.06), float3(.64, .68, .045), .02), 101)
    for (int i = 0; i < 2; i++) { float y = i == 0 ? .70 : -.74; float3 r = q - float3(0, y, .06); ADD(cyl(float3(r.y, r.x, r.z), .16, .70, .04), 101) ADD(cyl(float3(r.y, abs(r.x) - .78, r.z), .085, .10, .03), 11) ADD(length(float3(abs(r.x) - .92, r.y, r.z)) - .115, 13) }
    for (int i = 0; i < 4; i++) { float x = .40 - .26 * float(i); float low = i == 3 ? .06 : -.42; ADD(bar_(q, float3(x, .40, .0), float3(x, low, .0), .034, .034), 14) }
    ADD(box(q - float3(-.38, -.36, -.005), float3(.11, .11, .016), .01), 72)
""", ""),
    "cone": ("""
    float3 q = turny(turnx(p, .16), .24);
    ADD(box(q - float3(-.24, -.82, 0), float3(.56, .09, .46), .05), 14)
    { float3 c = q - float3(-.24, -.08, 0); float t = clamp((c.y + .66) / 1.50, 0.0, 1.0); float d = max(length(c.xz) - mix(.40, .08, t), abs(c.y - .09) - .75) * .8; float band = abs(c.y + .06) - .14; ADD(max(d, -band), 109) ADD(max(d, band), 71) }
    { float3 w_ = turny(q - float3(.50, -.40, .34), -.20); ADD(hoop(w_, .38, .095), 31) ADD(length(w_) - .12, 86) for (int i = 0; i < 3; i++) { float a = 2.094 * float(i) + 3.14159; ADD(bar_(w_, float3(0, 0, 0), float3(.37 * sin(a), .37 * cos(a), 0), .055, .055), 86) } }
""", ""),
    "inkstone": ("""
    float3 q = turny(turnx(p, .66), .16);
    { float3 c = q - float3(-.10, -.10, -.08); float3 d = float3(c.x, c.z, c.y); ADD(max(cyl(d, .80, .17, .07), -cyl(d - float3(0, .17, 0), .60, .10, .04)), 117)
      ADD(cyl(d - float3(0, .085, 0), .58, .020, .008), 14) }
    { float3 a = float3(-.44, -.46, .08), b = float3(.92, .72, .17); ADD(bar_(q, a + (b - a) * .34, b, .085, .085), 18) ADD(bar_(q, a + (b - a) * .26, a + (b - a) * .35, .122, .122), 72) ADD(bar_(q, a + (b - a) * .10, a + (b - a) * .27, .135, .112), 14) ADD(bar_(q, a, a + (b - a) * .11, .016, .135), 14) ADD(bar_(q, b, b + float3(.05, .045, 0), .100, .100), 72) }
""", ""),
    "filmcan": ("""
    float3 q = turny(turnx(p, .42), .24);
    { float3 c = q - float3(-.26, -.10, -.08); float d = max(length(float2(c.x, c.y)) - .66, abs(c.z) - .15); float hole = max(length(float2(c.x, c.y)) - .58, -(c.z - .00)); ADD(max(d, -hole), 86)
      ADD(max(length(float2(c.x, c.y)) - .52, abs(c.z - .06) - .055), 101) ADD(max(length(float2(c.x, c.y)) - .17, abs(c.z - .10) - .075), 13)
      for (int i = 0; i < 5; i++) { float a = 1.2566 * float(i); ADD(egg(c - float3(.34 * sin(a), .34 * cos(a), .12), float3(.100, .100, .025)), 14) } }
    { float3 l = turnz(q - float3(.40, .60, -.20), -.62); ADD(max(length(float2(l.x, l.y)) - .54, abs(l.z) - .065), 86) ADD(max(length(float2(l.x, l.y)) - .26, abs(l.z - .070) - .016), 72) }
    { float3 f = q - float3(.36, -.66, .16); ADD(box(f, float3(.72, .25, .022), .012), 11)
      for (int i = 0; i < 3; i++) { ADD(box(f - float3(-.46 + .46 * float(i), 0, .026), float3(.18, .135, .008), .006), 96) }
      for (int i = 0; i < 10; i++) { float x = -.63 + .14 * float(i); ADD(box(f - float3(x, .195, .026), float3(.038, .030, .008), .006), 71) ADD(box(f - float3(x, -.195, .026), float3(.038, .030, .008), .006), 71) } }
""", ""),
    "stereoscope": ("""
    float3 q = turny(turnx(p, .34), -.66);
    ADD(box(q - float3(-.62, .06, 0), float3(.24, .34, .52), .12), 11)
    for (int i = 0; i < 2; i++) { float z = i == 0 ? -.24 : .24; float3 l = q - float3(-.89, .06, z); ADD(cyl(float3(l.y, l.x, l.z), .17, .12, .03), 13) ADD(cyl(float3(l.y, l.x + .115, l.z), .115, .022, .008), 20) }
    ADD(box(q - float3(-.36, .06, 0), float3(.030, .37, .55), .012), 13)
    ADD(box(q - float3(.20, -.30, 0), float3(.92, .075, .10), .03), 18)
    ADD(bar_(q, float3(-.46, -.34, 0), float3(-.46, -.86, 0), .11, .095), 11) ADD(egg(q - float3(-.46, -.90, 0), float3(.20, .08, .18)), 13)
    { float3 c = q - float3(.88, .18, 0); ADD(box(c, float3(.035, .46, .66), .015), 101) for (int i = 0; i < 2; i++) { float z = i == 0 ? -.31 : .31; ADD(box(c - float3(-.040, .03, z), float3(.010, .34, .27), .006), 96) ADD(egg(c - float3(-.052, -.18, z), float3(.012, .14, .23)), 82) ADD(length(c - float3(-.052, .22, z + .10)) - .070, 104) } }
    ADD(box(q - float3(.88, -.27, 0), float3(.085, .065, .34), .025), 13)
""", ""),
    "postbox": ("""
    float3 q = turny(p, .30);
    ADD(cyl(q - float3(0, -.80, 0), .56, .12, .05), 14) ADD(cyl(q - float3(0, -.12, 0), .48, .60, .04), 79)
    ADD(cyl(q - float3(0, .50, 0), .58, .085, .04), 14) { float3 d = q - float3(0, .56, 0); ADD(max(egg(d, float3(.50, .34, .50)), -d.y) * .85, 79) } ADD(length(q - float3(0, .92, 0)) - .095, 13)
    ADD(box(q - float3(0, .20, .47), float3(.28, .095, .050), .03), 13) ADD(box(q - float3(0, .20, .53), float3(.21, .032, .010), .006), 14)
    ADD(box(turnz(q - float3(.04, .30, .60), .14), float3(.19, .14, .016), .008), 71) ADD(length(q - float3(.04, .30, .63)) - .040, 72)
    ADD(box(q - float3(0, -.30, .475), float3(.22, .24, .020), .02), 13) ADD(box(q - float3(0, -.30, .50), float3(.18, .20, .012), .01), 101)
""", ""),
    "tuningfork": ("""
    float3 q = turny(turnx(p, .24), .34);
    ADD(box(q - float3(0, -.62, 0), float3(.82, .24, .42), .05), 18) ADD(box(q - float3(.83, -.62, 0), float3(.012, .15, .28), .006), 14) ADD(box(q - float3(0, -.36, 0), float3(.20, .035, .20), .015), 13)
    ADD(bar_(q, float3(0, -.36, 0), float3(0, -.06, 0), .080, .080), 86)
    { float3 u_ = q - float3(0, .24, 0); ADD(max(both(abs(length(u_.xy) - .30) - .085, abs(u_.z) - .085, .03), u_.y) * .9, 86) }
    for (int i = 0; i < 2; i++) { float x = i == 0 ? -.30 : .30; ADD(bar_(q, float3(x, .24, 0), float3(x, .90, 0), .090, .090), 86) }
    ADD(bar_(q, float3(.40, -.30, .34), float3(.90, .26, .40), .040, .040), 11) ADD(length(q - float3(.94, .31, .40)) - .14, 72)
""", ""),
    "snowglobe": ("""
    float3 q = turny(turnx(p, .10), .30);
    ADD(cyl(q - float3(0, -.72, 0), .62, .17, .06), 11) ADD(ringy(q - float3(0, -.53, 0), .56, .060), 13)
    { float3 g = q - float3(0, .14, 0); ADD(hoop(g, .76, .030), 86) }
    ADD(egg(q - float3(0, -.44, 0), float3(.54, .15, .50)), 71)
    ADD(box(q - float3(-.20, -.18, .06), float3(.20, .18, .17), .02), 72) { float3 r = q - float3(-.20, .00, .06); ADD(max(max((abs(r.x) + r.y - .27) * .707, -r.y), abs(r.z) - .21) * .9, 11) } ADD(box(q - float3(-.20, -.24, .24), float3(.055, .090, .010), .006), 85)
    for (int i = 0; i < 3; i++) { float y = -.22 + .18 * float(i); float r = .24 - .06 * float(i); ADD(bar_(q, float3(.26, y, 0), float3(.26, y + .24, 0), r, .010), 108) }
    for (int i = 0; i < 12; i++) { float t = float(i); float a = 2.39996 * t; float3 c = float3(.46 * sin(a), .10 + .05 * t, .30 * cos(a)); ADD(length(q - c) - .034, 71) }
""", ""),
    "kaleidoscope": ("""
    float3 q = turny(turnx(p, .30), -.62);
    { float3 r = float3(q.x, q.z + .20, q.y); ADD(cyl(r, .42, .66, .05), 107) for (int i = 0; i < 3; i++) { ADD(cyl(float3(r.x, r.y - (-.44 + .34 * float(i)), r.z), .44, .055, .02), 13) } }
    { float3 e = q - float3(0, 0, .50); ADD(cyl(float3(e.x, e.z, e.y), .64, .10, .03), 13) ADD(cyl(float3(e.x, e.z - .10, e.y), .54, .020, .008), 14) ADD(hoop(e - float3(0, 0, .12), .58, .060), 13)
      ADD(length(e - float3(0, 0, .14)) - .12, 104) for (int i = 0; i < 6; i++) { float a = 1.0472 * float(i); int c = i % 2 == 0 ? 31 : 72; ADD(length(e - float3(.26 * sin(a), .26 * cos(a), .13)) - .115, c)
        int c2 = i % 2 == 0 ? 109 : 71; ADD(length(e - float3(.42 * sin(a + .52), .42 * cos(a + .52), .12)) - .085, c2) } }
    ADD(cyl(float3(q.x, q.z + .92, q.y), .20, .10, .03), 14)
""", ""),
    "ship": ("""
    float3 q = turny(turnx(p, .12), .34);
    { float3 g = q - float3(0, -.42, 0); float hull = max(max(box(g, float3(.94, .24, .36), .10), (abs(g.x) - .70 + g.y * -.9) * .7), abs(g.z) - .36); ADD(max(hull, -g.y - .02), 14) ADD(max(hull, g.y + .02) , 72) ADD(box(g - float3(0, .25, 0), float3(.90, .035, .36), .015), 18) }
    for (int i = 0; i < 3; i++) { float x = -.34 + .34 * float(i); int c = i == 0 ? 104 : (i == 1 ? 31 : 109); ADD(box(q - float3(x, -.02, 0), float3(.155, .13, .24), .02), c) if (i < 2) { int c2 = i == 0 ? 108 : 71; ADD(box(q - float3(x, .25, 0), float3(.155, .13, .24), .02), c2) } }
    ADD(box(q - float3(-.70, .08, 0), float3(.16, .26, .22), .04), 71) ADD(box(q - float3(-.70, .18, .225), float3(.11, .055, .010), .006), 20) ADD(cyl(q - float3(-.72, .48, 0), .090, .15, .02), 72) ADD(cyl(q - float3(-.72, .63, 0), .095, .035, .01), 14)
    ADD(box(q - float3(0, -.76, .06), float3(1.02, .085, .56), .06), 105)
    for (int k = 0; k < 2; k++) { for (int i = 0; i < 12; i++) { float x0 = -.62 + .10 * float(i) + .14 * float(k), x1 = x0 + .10; float z = .44 + .13 * float(k); ADD(bar_(q, float3(x0, -.67, z + .032 * sin(x0 * 11)), float3(x1, -.67, z + .032 * sin(x1 * 11)), .022, .022), 71) } }
""", ""),
    "horn": ("""
    float3 q = turny(turnx(p, .12), -.30);
    ADD(egg(q - float3(-.66, -.16, 0), float3(.32, .36, .32)), 113) ADD(cyl(float3(q.y + .16, q.x + .32, q.z), .10, .08, .02), 13)
    ADD(bar_(q, float3(-.34, -.16, 0), float3(-.02, -.16, 0), .10, .10), 13)
    { float3 c = q - float3(-.02, .14, 0); ADD(max(both(abs(length(c.xy) - .30) - .085, abs(c.z) - .085, .04), c.x * -1.0 - .0) * .9, 13) }
    ADD(bar_(q, float3(-.02, .44, 0), float3(.16, .44, 0), .085, .10), 13) ADD(bar_(q, float3(.16, .44, 0), float3(.50, .44, 0), .10, .20), 13) ADD(bar_(q, float3(.50, .44, 0), float3(.74, .44, 0), .20, .42), 13)
    ADD(hoop(turny(q - float3(.76, .44, 0), 1.5708), .42, .055), 13)
    ADD(box(q - float3(-.02, -.70, 0), float3(.30, .070, .22), .03), 11) ADD(bar_(q, float3(-.02, -.66, 0), float3(-.02, -.18, 0), .060, .060), 14)
""", ""),
    "easel": ("""
    float3 q = turny(p, .28);
    for (int i = 0; i < 2; i++) { float s = i == 0 ? -1.0 : 1.0; ADD(bar_(q, float3(.62 * s, -.92, .08), float3(.14 * s, .90, -.06), .065, .065), 18) } ADD(bar_(q, float3(0, -.82, -.56), float3(0, .80, -.10), .055, .055), 18)
    ADD(box(q - float3(0, -.40, .10), float3(.74, .060, .14), .025), 18)
    ADD(box(q - float3(0, .16, .07), float3(.66, .50, .060), .02), 71)
    ADD(box(q - float3(0, .30, .135), float3(.58, .30, .010), .006), 96) ADD(egg(q - float3(-.20, .00, .14), float3(.34, .20, .022)), 82) ADD(egg(q - float3(.26, -.06, .145), float3(.36, .15, .022)), 108) ADD(length(q - float3(.28, .42, .13)) - .10, 104)
    ADD(box(q - float3(0, -.19, .14), float3(.58, .11, .012), .006), 94)
    ADD(box(q - float3(0, .72, .02), float3(.12, .075, .085), .025), 11)
""", ""),
    "xylophone": ("""
    float3 q = turny(turnx(p, .62), .20); q *= .87;
    for (int i = 0; i < 6; i++) { float x = -.70 + .28 * float(i); float half_ = .70 - .075 * float(i); int c = i == 0 ? 106 : (i == 1 ? 109 : (i == 2 ? 104 : (i == 3 ? 108 : (i == 4 ? 105 : 107)))); ADD(box(q - float3(x, -.10, .08), float3(.115, half_, .060), .04), c)
      for (int j = 0; j < 2; j++) { float y = (j == 0 ? -1.0 : 1.0) * (half_ - .14) - .10; ADD(length(q - float3(x, y, .15)) - .040, 86) } }
    for (int j = 0; j < 2; j++) { float s = j == 0 ? -1.0 : 1.0; ADD(bar_(q, float3(-.92, -.10 + .48 * s, -.06), float3(.92, -.10 + .24 * s, -.06), .075, .075), 18) }
    ADD(bar_(q, float3(-.80, -.90, .24), float3(.36, -.72, .24), .050, .050), 18) ADD(length(q - float3(.46, -.70, .24)) - .14, 72)
""", ""),
    "projector": ("""
    float3 q = turny(turnx(p, .28), .48);
    ADD(box(q - float3(0, -.46, -.06), float3(.66, .30, .50), .10), 95) ADD(box(q - float3(0, -.79, -.06), float3(.62, .05, .46), .02), 14)
    ADD(cyl(q - float3(0, -.08, -.10), .54, .085, .02), 14) for (int i = 0; i < 16; i++) { float a = .3927 * float(i); ADD(box(turny(q - float3(.44 * sin(a), .08, -.10 + .44 * cos(a)), -a), float3(.042, .11, .070), .012), 71) } ADD(cyl(q - float3(0, .06, -.10), .17, .10, .03), 72)
    { float3 l = q - float3(-.30, -.46, .50); ADD(cyl(float3(l.x, l.z, l.y), .21, .17, .03), 86) ADD(hoop(l - float3(0, 0, .17), .18, .045), 14) ADD(egg(l - float3(0, 0, .17), float3(.15, .15, .050)), 85) }
    for (int i = 0; i < 2; i++) { ADD(length(q - float3(.20 + .24 * float(i), -.46, .46)) - .070, 13) }
""", ""),
    "stool": ("""
    float3 q = turny(turnx(p, .30), .30); q.z += .22;
    ADD(cyl(q - float3(-.10, .36, 0), .70, .11, .06), 18)
    for (int i = 0; i < 3; i++) { float a = 2.0944 * float(i) + .5; ADD(bar_(q, float3(-.10 + .42 * sin(a), .30, .42 * cos(a)), float3(-.10 + .66 * sin(a), -.86, .66 * cos(a)), .095, .080), 18) }
    ADD(ringy(q - float3(-.10, -.38, 0), .52, .050), 18)
    ADD(bar_(q, float3(.08, -.92, .74), float3(.98, -.86, .40), .048, .048), 86) ADD(bar_(q, float3(.98, -.86, .40), float3(.98, -.54, .40), .048, .048), 86)
""", ""),
    "parkingmeter": ("""
    float3 q = turny(p, .34);
    ADD(egg(q - float3(0, -.86, 0), float3(.44, .11, .34)), 92) ADD(bar_(q, float3(0, -.84, 0), float3(0, -.24, 0), .13, .11), 86)
    ADD(box(q - float3(0, -.06, 0), float3(.44, .24, .26), .09), 114)
    { float3 d = q - float3(0, .24, 0); ADD(max(length(float2(d.x, d.y)) - .60, max(abs(d.z) - .24, -d.y - .10)) * .9, 114) }
    { float3 d = q - float3(0, .30, .25); ADD(max(length(float2(d.x, d.y)) - .44, max(abs(d.z) - .025, -d.y)), 71) ADD(max(abs(length(float2(d.x, d.y)) - .46) - .035, max(abs(d.z) - .040, -d.y)), 13)
      for (int i = 0; i < 5; i++) { float a = -1.20 + .60 * float(i); ADD(bar_(d, float3(.30 * sin(a), .30 * cos(a), .03), float3(.38 * sin(a), .38 * cos(a), .03), .022, .022), 14) } ADD(bar_(d, float3(0, .02, .05), float3(.22, .26, .05), .032, .014), 72) ADD(length(d - float3(0, .02, .05)) - .055, 14) }
    ADD(box(q - float3(-.14, -.08, .27), float3(.035, .12, .020), .012), 13) ADD(cyl(float3(q.x - .16, q.z - .28, q.y + .08), .095, .035, .015), 86)
""", ""),
    "hatstand": ("""
    float3 q = turny(p, .20);
    ADD(bar_(q, float3(0, -.82, 0), float3(0, .50, 0), .080, .070), 11)
    for (int i = 0; i < 3; i++) { float a = 2.0944 * float(i); ADD(bar_(q, float3(0, -.66, 0), float3(.52 * sin(a), -.90, .40 * cos(a)), .070, .060), 11) }
    ADD(bar_(q, float3(0, .00, 0), float3(-.52, .14, .08), .050, .050), 11) ADD(bar_(q, float3(0, -.30, 0), float3(.52, -.16, .08), .050, .050), 11)
    { float3 g = turnz(q - float3(.02, .62, .04), -.10); ADD(cyl(g, .52, .030, .02), 94) ADD(egg(g - float3(0, .08, 0), float3(.30, .26, .30)), 94) ADD(cyl(g - float3(0, .09, 0), .305, .050, .01), 14) }
    { float3 g = turnz(q - float3(-.56, .14, .12), .30); ADD(egg(g - float3(0, .04, 0), float3(.32, .24, .30)), 31) ADD(egg(g - float3(0, -.07, .20), float3(.27, .050, .22)), 31) ADD(length(g - float3(0, .29, 0)) - .055, 71) }
    { float3 g = turnz(q - float3(.56, -.22, .12), -.34); ADD(egg(g, float3(.30, .27, .28)), 72) ADD(egg(g - float3(0, -.16, 0), float3(.32, .085, .30)), 71) ADD(length(g - float3(0, .30, 0)) - .115, 71) }
""", ""),
}
