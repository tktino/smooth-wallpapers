"""The new look, twenty more: real things with material and light, each for one app.
A thing: (shape, look). Materials are those of the batches before; no shape writes to a part of a point."""
from newfive import STUFF

THINGS = {
    "sewing": ("""
    float3 q = turny(turnx(p, .24), .30);
    ADD(box(q - float3(0, -.72, 0), float3(.94, .11, .44), .05), 18)
    ADD(box(q - float3(.54, -.16, 0), float3(.22, .46, .20), .14), 79) ADD(box(q - float3(-.06, .34, 0), float3(.72, .17, .19), .14), 79) ADD(box(q - float3(-.62, .10, 0), float3(.19, .30, .18), .12), 79)
    ADD(bar_(q, float3(-.62, -.20, 0), float3(-.62, -.56, 0), .028, .012), 86) ADD(box(q - float3(-.62, -.58, .02), float3(.14, .030, .13), .012), 86)
    { float3 c = q - float3(.86, .20, 0); ADD(cyl(float3(c.y, c.x, c.z), .26, .075, .03), 13) }
    ADD(cyl(q - float3(.14, .66, 0), .13, .15, .02), 72) ADD(cyl(q - float3(.14, .83, 0), .18, .030, .012), 18) ADD(cyl(q - float3(.14, .51, 0), .18, .030, .012), 18)
    ADD(box(q - float3(-.30, -.585, .30), float3(.56, .020, .18), .008), 104)
""", ""),
    "slab": ("""
    float3 q = turny(turnx(p, .18), .30);
    { float top = .68 + .10 * sin(q.x * 7.0) + .08 * abs(fract(q.x * 2.3) - .5); float body = max(box(q - float3(0, -.04, 0), float3(.76, .92, .18), .08), q.y - top); ADD(body * .7, 117) }
    for (int j = 0; j < 2; j++) { for (int i = 0; i < 3; i++) { float3 c = q - float3(-.44 + .44 * float(i), .18 - .50 * float(j), .19); int k = j == 0 ? (i == 2 ? 2 : 0) : (i == 0 ? 3 : (i == 1 ? 1 : 2));
      if (k == 0) { ADD(bar_(c, float3(-.15, 0, 0), float3(.15, 0, 0), .070, .016), 11) }
      if (k == 1) { ADD(bar_(c, float3(0, .15, 0), float3(0, -.15, 0), .070, .016), 11) }
      if (k == 2) { ADD(hoop(c, .12, .038), 11) }
      if (k == 3) { float3 last = float3(-.15, 0, 0); for (int m_ = 1; m_ <= 8; m_++) { float x = -.15 + .0375 * float(m_); float3 nx = float3(x, .060 * sin((x + .15) * 20.944), 0); ADD(bar_(c, last, nx, .034, .034), 11) last = nx; } } } }
""", ""),
    "padlock": ("""
    float3 q = turny(p, .34);
    ADD(box(q - float3(0, -.36, 0), float3(.66, .52, .26), .14), 13)
    { float3 a = q - float3(0, .20, 0); ADD(max(both(abs(length(a.xy) - .44) - .105, abs(a.z) - .105, .06), -a.y) * .9, 86) }
    for (int i = 0; i < 2; i++) { float x = i == 0 ? -.44 : .44; ADD(bar_(q, float3(x, .24, 0), float3(x, .12, 0), .105, .105), 86) }
    ADD(length(q - float3(0, -.26, .27)) - .11, 14) ADD(box(q - float3(0, -.46, .26), float3(.050, .16, .030), .02), 14)
    for (int i = 0; i < 4; i++) { float3 c = float3(i % 2 == 0 ? -.50 : .50, i < 2 ? -.02 : -.70, .27); ADD(length(q - c) - .060, 111) }
""", ""),
    "hourglass": ("""
    float3 q = turny(turnx(p, .14), .30);
    ADD(cyl(q - float3(0, .80, 0), .60, .085, .04), 11) ADD(cyl(q - float3(0, -.80, 0), .60, .085, .04), 11)
    for (int i = 0; i < 3; i++) { float a = 2.0944 * float(i) + 1.05; ADD(bar_(q, float3(.48 * sin(a), -.74, .48 * cos(a)), float3(.48 * sin(a), .74, .48 * cos(a)), .065, .065), 13) }
    { float t = clamp(abs(q.y) / .70, 0.0, 1.0); float r = mix(.055, .38, sqrt(t)); float wall = abs(length(q.xz) - r) - .010; float ribs = abs(fract(atan2(q.x, q.z) * .955) - .5) - .045; ADD(max(max(wall, abs(q.y) - .72), ribs * .1) * .7, 86) }
    ADD(ringy(q - float3(0, .70, 0), .38, .030), 86) ADD(ringy(q - float3(0, -.70, 0), .38, .030), 86) ADD(ringy(q, .070, .035), 13)
    ADD(bar_(q, float3(0, -.72, 0), float3(0, -.34, 0), .32, .02), 104) ADD(bar_(q, float3(0, .10, 0), float3(0, .46, 0), .03, .29), 104) ADD(bar_(q, float3(0, -.36, 0), float3(0, .06, 0), .022, .022), 104)
""", ""),
    "conch": ("""
    float3 q = turny(turnx(p, .20), .20); q = turnz(q, .42);
    for (int i = 0; i < 9; i++) { float t = float(i) / 8.0; float x = -.66 + 1.20 * t * (1.55 - .55 * t); float r = .46 - .39 * t; int c = i % 2 == 0 ? 101 : 110; ADD(egg(q - float3(x, -.02 + .05 * t, 0), float3(r * .62, r, r)), c)
      if (i < 6) { ADD(length(q - float3(x, -.02 + .05 * t + r * .96, .06)) - (.085 - .009 * float(i)), 101) } }
    ADD(egg(q - float3(-.56, -.18, .22), float3(.40, .28, .22)), 101)
    { float3 last = float3(-.88, -.30, .40); for (int i = 1; i <= 8; i++) { float k = float(i) / 8.0; float3 nx = float3(-.88 + .70 * k, -.30 + .16 * k - .10 * sin(k * 3.14159), .40 + .08 * sin(k * 3.14159)); float wide = .020 + .055 * sin(k * 2.9); ADD(bar_(q, last, nx, wide, wide), 110) last = nx; } }
    ADD(bar_(q, float3(-.76, -.22, .06), float3(-1.00, -.62, .10), .14, .045), 110)
""", ""),
    "sandwichboard": ("""
    float3 q = turny(p, .36);
    for (int i = 0; i < 2; i++) { float s = i == 0 ? 1.0 : -1.0; float3 r = turnx(q - float3(0, -.04, .30 * s), .22 * s); ADD(box(r, float3(.66, .82, .050), .02), 18) ADD(box(r - float3(0, .02, .055 * s), float3(.54, .68, .016), .008), 14)
      if (i == 0) { for (int j = 0; j < 4; j++) { float len_ = j % 2 == 0 ? .38 : .28; int c = j == 0 ? 104 : 71; ADD(box(r - float3(-.40 + len_, .46 - .26 * float(j), .078), float3(len_, .045, .008), .006), c) } ADD(length(r - float3(.28, -.46, .08)) - .10, 72) } }
    ADD(bar_(q, float3(-.62, .78, 0), float3(.62, .78, 0), .060, .060), 13)
""", ""),
    "teaset": ("""
    float3 q = turny(turnx(p, .42), .18);
    ADD(cyl(q - float3(0, -.72, .06), .98, .055, .025), 11)
    { float3 c = q - float3(0, -.20, -.26); ADD(egg(c, float3(.44, .42, .42)), 79) ADD(egg(c - float3(0, .40, 0), float3(.24, .09, .23)), 79) ADD(length(c - float3(0, .52, 0)) - .085, 13) ADD(bar_(c, float3(.34, -.06, 0), float3(.82, .30, .04), .115, .065), 79)
      { float3 g = c - float3(-.37, .02, 0); ADD(max(both(abs(length(g.xy) - .22) - .065, abs(g.z) - .065, .03), g.x) * .9, 79) } }
    for (int i = 0; i < 3; i++) { float3 c = q - float3(-.58 + .58 * float(i), -.50, .50 + .12 * float(i == 1)); float cup = max(cyl(c, .21, .17, .05), -cyl(c - float3(0, .12, 0), .16, .12, .02)); ADD(cup, 71) ADD(cyl(c - float3(0, .085, 0), .155, .020, .006), 102) ADD(ringy(c - float3(0, .17, 0), .19, .022), 13) }
""", ""),
    "treehouse": ("""
    float3 q = turny(turnx(p, .14), .26);
    ADD(bar_(q, float3(0, -.86, -.04), float3(0, .10, -.10), .20, .14), 11)
    ADD(egg(q - float3(-.52, .40, -.36), float3(.50, .44, .32)), 82) ADD(egg(q - float3(.54, .34, -.36), float3(.48, .42, .32)), 108) ADD(egg(q - float3(.04, .72, -.40), float3(.54, .36, .30)), 82)
    ADD(box(q - float3(0, -.08, .06), float3(.58, .055, .38), .02), 18) ADD(box(q - float3(-.04, .20, .02), float3(.36, .25, .26), .03), 30)
    { float3 r = q - float3(-.04, .58, .02); ADD(max(max((abs(r.x) * .72 + r.y - .24) * .8, -r.y - .14), abs(r.z) - .34) * .9, 72) }
    ADD(box(q - float3(-.16, .14, .29), float3(.085, .15, .014), .01), 14) ADD(box(q - float3(.14, .24, .29), float3(.090, .090, .014), .01), 85)
    for (int i = 0; i < 2; i++) { float x = i == 0 ? .26 : .54; ADD(bar_(q, float3(x, -.10, .44), float3(x + .10, -.90, .56), .032, .032), 18) }
    for (int j = 0; j < 5; j++) { float t = .12 + .19 * float(j); ADD(bar_(q, float3(.26 + .10 * t, -.10 - .80 * t, .44 + .12 * t), float3(.54 + .10 * t, -.10 - .80 * t, .44 + .12 * t), .030, .030), 18) }
    ADD(egg(q - float3(0, -.90, 0), float3(.82, .10, .46)), 82)
""", ""),
    "crown": ("""
    float3 q = turny(turnx(p, .26), .24);
    ADD(box(q - float3(0, -.62, 0), float3(.88, .20, .56), .18), 107) for (int i = 0; i < 4; i++) { float3 c = float3(i % 2 == 0 ? -.90 : .90, -.64, i < 2 ? .54 : -.54); ADD(length(q - c) - .095, 13) }
    { float3 c = q - float3(0, -.20, 0); float round_ = length(c.xz); float a = atan2(c.x, c.z); float top = .10 + .44 * pow(1.0 - abs(fract(a * .955) - .5) * 2.0, 1.4); float band = max(max(abs(round_ - .50) - .11, -c.y - .26), (c.y - top) * .38); ADD(band, 13)
      ADD(ringy(c - float3(0, -.22, 0), .54, .055), 13) for (int i = 0; i < 6; i++) { float b = 1.0472 * float(i); int m_ = i % 2 == 0 ? 106 : 108; ADD(length(c - float3(.56 * sin(b), -.07, .56 * cos(b))) - .085, m_) ADD(length(c - float3(.50 * sin(b + .5236), .58, .50 * cos(b + .5236))) - .070, 90) } }
    ADD(egg(q - float3(0, -.20, 0), float3(.46, .28, .46)), 73)
""", ""),
    "tophat": ("""
    float3 q = turny(turnx(p, .26), .20);
    { float3 c = turnz(q - float3(-.14, -.20, 0), .10); ADD(cyl(c - float3(0, -.54, 0), .86, .065, .04), 107) ADD(cyl(c, .52, .56, .05), 107) ADD(cyl(c - float3(0, -.34, 0), .535, .13, .02), 101) ADD(ringy(c - float3(0, .54, 0), .48, .030), 107) }
    ADD(bar_(q, float3(.36, -.78, .66), float3(.92, .46, .52), .065, .065), 14) ADD(bar_(q, float3(.80, .20, .55), float3(.92, .46, .52), .075, .075), 71)
    { float3 c = q - float3(.74, .74, .40); for (int i = 0; i < 5; i++) { float a = 1.2566 * float(i); ADD(bar_(c, float3(0, 0, 0), float3(.21 * sin(a), .21 * cos(a), 0), .085, .008), 104) } }
""", ""),
    "colorwheel": ("""
    float3 q = turny(turnx(p, .26), .30);
    ADD(box(q - float3(0, -.88, -.10), float3(.62, .08, .34), .03), 11) ADD(bar_(q, float3(0, -.84, -.14), float3(0, -.20, -.16), .11, .09), 18)
    { float3 c = q - float3(0, .12, 0); float r = length(c.xy); float disc_ = max(r - .80, abs(c.z) - .075); float a = fract(atan2(c.x, c.y) * .159155 + 1.0); int k = int(a * 8.0);
      int col = k == 0 ? 106 : (k == 1 ? 109 : (k == 2 ? 104 : (k == 3 ? 108 : (k == 4 ? 31 : (k == 5 ? 105 : (k == 6 ? 107 : 103))))));
      ADD(disc_ * .9, col) ADD(hoop(c, .81, .050), 71) ADD(egg(c - float3(0, 0, .09), float3(.17, .17, .080)), 71) ADD(length(c - float3(0, 0, .17)) - .060, 13) }
""", ""),
    "painttubes": ("""
    float3 q = turny(turnx(p, .20), .18);
    for (int i = 0; i < 2; i++) { float3 at = i == 0 ? float3(-.36, .10, -.14) : float3(.40, -.04, .16); float3 g = turnz(q - at, i == 0 ? .34 : -.42); int c = i == 0 ? 31 : 72;
      { float t = clamp((g.y + .56) / 1.08, 0.0, 1.0); float wide = mix(.20, .31, t); float deep = mix(.21, .055, t); float body = max((length(float2(g.x / wide, g.z / deep)) - 1.0) * deep, abs(g.y + .02) - .54); ADD(body * .7, 86) ADD(max(body - .012, abs(g.y - .02) - .22) * .7, c) }
      ADD(box(g - float3(0, .57, 0), float3(.32, .060, .055), .025), 86) ADD(cyl(g - float3(0, -.64, 0), .11, .060, .02), 86) if (i == 0) { ADD(cyl(g - float3(0, -.78, 0), .17, .095, .035), c) } }
    ADD(bar_(q, float3(.11, -.68, .17), float3(-.04, -.83, .34), .065, .075), 72) ADD(egg(q - float3(-.26, -.86, .42), float3(.38, .095, .22)), 72) ADD(egg(q - float3(-.08, -.83, .36), float3(.17, .11, .14)), 72)
    ADD(cyl(q - float3(.74, -.82, .42), .17, .095, .035), 72)
""", ""),
    "armillary": ("""
    float3 q = turny(p, .24);
    ADD(cyl(q - float3(0, -.86, 0), .52, .075, .04), 11) ADD(bar_(q, float3(0, -.82, 0), float3(0, -.52, 0), .11, .07), 13)
    { float3 c = q - float3(0, .16, 0); ADD(hoop(c, .70, .052), 13) ADD(hoop(turny(c, 1.05), .66, .045), 86) ADD(ringy(turnz(c, .46), .62, .050), 111) ADD(ringy(turnz(c, -.20), .48, .034), 13)
      ADD(bar_(c, float3(-.42, -.62, 0), float3(.42, .62, 0), .030, .030), 86) ADD(length(c) - .22, 105) ADD(length(c - float3(.45, .66, 0)) - .085, 104) }
""", ""),
    "yoyo": ("""
    float3 q = turny(turnx(p, .10), .46); q.z += .06;
    { float3 c = q - float3(0, -.26, 0);
      for (int i = 0; i < 2; i++) { float z = i == 0 ? -.23 : .23; float3 g = c - float3(0, 0, z); float disc_ = max(length(g.xy) - .62, abs(g.z) - .115); ADD((disc_ - .045) * .9, 79) }
      ADD(cyl(float3(c.x, c.z, c.y), .15, .20, .02), 86)
      ADD(hoop(c - float3(0, 0, .40), .40, .040), 71) ADD(egg(c - float3(0, 0, .39), float3(.19, .19, .075)), 13) }
    { float3 last = float3(.0, -.20, 0); for (int i = 1; i <= 12; i++) { float k = float(i) / 12.0; float j = 1.0 - k; float3 nx = float3(2.0 * j * k * -.04 + k * k * .32, j * j * -.20 + 2.0 * j * k * .80 + k * k * .76, .02 * k); ADD(bar_(q, last, nx, .030, .030), 71) last = nx; } }
    ADD(hoop(q - float3(.50, .76, .02), .19, .055), 72)
""", ""),
    "wheelbarrow": ("""
    float3 q = turny(turnx(p, .46), .20);
    { float3 c = q - float3(-.10, -.06, 0); float wide = .58 + .34 * c.y; float tub = max(max(abs(c.x) - wide - .16, abs(c.y) - .30), abs(c.z) - .40); float in_ = max(max(abs(c.x) - wide - .07, -c.y + .0), abs(c.z) - .31); ADD(max(tub, -in_) * .8, 79) }
    { float3 w_ = q - float3(.58, -.64, .14); ADD(hoop(w_, .22, .095), 113) ADD(length(w_) - .085, 86) }
    ADD(bar_(q, float3(.58, -.64, .14), float3(.10, -.36, .30), .045, .045), 14) ADD(bar_(q, float3(-.30, -.36, .28), float3(-.50, -.82, .30), .060, .060), 14) for (int i = 0; i < 2; i++) { float z = i == 0 ? -.34 : .34; ADD(bar_(q, float3(.20, -.34, z), float3(-1.02, .06, z), .060, .060), 18) ADD(bar_(q, float3(-1.02, .06, z), float3(-1.20, .12, z), .095, .095), 14) }
    ADD(box(q - float3(-.40, .30, 0), float3(.22, .20, .24), .04), 30) ADD(box(turnz(q - float3(.14, .36, .04), .16), float3(.24, .24, .22), .04), 70) ADD(length(q - float3(.52, .24, .08)) - .20, 109)
""", ""),
    "steamer": ("""
    float3 q = turny(turnx(p, .46), .20);
    for (int i = 0; i < 2; i++) { float3 c = q - float3(-.14, -.66 + .40 * float(i), 0); ADD(cyl(c, .76, .17, .03), 18) ADD(ringy(c - float3(0, .12, 0), .77, .036), 30) ADD(ringy(c - float3(0, -.12, 0), .77, .036), 30) }
    { float3 c = q - float3(-.14, -.04, 0); ADD(max(length(c.xz) - .68, abs(c.y) - .05), 30) float3 g = turny(c - float3(0, .07, 0), .6); ADD(egg(g, float3(.74, .040, .56)), 82) ADD(bar_(g, float3(-.70, .03, 0), float3(.70, .03, 0), .022, .010), 108) ADD(egg(turny(g, -1.0), float3(.70, .030, .34)), 82) }
    for (int i = 0; i < 3; i++) { float3 at = i == 0 ? float3(-.50, .14, .18) : (i == 1 ? float3(.24, .14, .22) : float3(-.12, .14, -.34)); float3 c = turny(q - at, .5 - .5 * float(i));
      { float d = max(egg(c, float3(.40, .30, .205)), -c.y - .02); ADD(d * .9, 76) }
      for (int j = 0; j < 6; j++) { float t = -1.0 + .4 * float(j); float x = .30 * t; float y = .30 * sqrt(max(1.0 - x * x / .16, .0)); ADD(egg(c - float3(x, y, 0), float3(.048, .060, .100)), 101) } }
    { float3 c = turnz(q - float3(.80, -.40, .06), 1.20); ADD(cyl(c, .56, .065, .03), 18) ADD(ringy(c, .58, .045), 30) ADD(box(c - float3(0, -.095, 0), float3(.19, .040, .055), .02), 30) }
""", ""),
    "milkshake": ("""
    float3 q = turny(turnx(p, .14), .24);
    ADD(cyl(q - float3(0, -.86, 0), .40, .055, .03), 86) ADD(bar_(q, float3(0, -.84, 0), float3(0, -.60, 0), .09, .09), 86)
    { float t = clamp((q.y + .60) / .92, 0.0, 1.0); float r = mix(.22, .50, t); ADD(max(length(q.xz) - r, abs(q.y + .14) - .46) * .85, 103) }
    ADD(ringy(q - float3(0, .32, 0), .50, .040), 86)
    ADD(egg(q - float3(0, .40, 0), float3(.45, .19, .45)), 76) ADD(egg(q - float3(.02, .56, 0), float3(.29, .16, .29)), 76) ADD(egg(q - float3(0, .70, 0), float3(.16, .12, .16)), 76) ADD(length(q - float3(.22, .66, .20)) - .12, 106) ADD(bar_(q, float3(.22, .76, .20), float3(.32, .92, .20), .016, .016), 82)
    for (int i = 0; i < 6; i++) { float a = -.90 + .00; float t = float(i) / 6.0; int c = i % 2 == 0 ? 31 : 71; ADD(bar_(q, float3(-.18 - .36 * t, .36 + .60 * t, .04), float3(-.18 - .36 * (t + .167), .36 + .60 * (t + .167), .04), .070, .070), c) }
""", ""),
    "pizzapeel": ("""
    float3 q = turny(turnx(p, .56), .14); q = turnz(q, -.70);
    ADD(cyl(float3(q.x, q.z + .06, q.y - .24), .70, .055, .03), 18) ADD(box(q - float3(0, -.62, -.06), float3(.13, .34, .055), .04), 18) ADD(bar_(q, float3(0, -.92, -.06), float3(0, -1.10, -.06), .10, .10), 11)
    { float3 c = float3(q.x, q.z - .06, q.y - .26); ADD(cyl(c, .60, .055, .03), 23) ADD(ringy(c - float3(0, .045, 0), .55, .075), 110) ADD(cyl(c - float3(0, .055, 0), .48, .018, .008), 76) }
    for (int i = 0; i < 6; i++) { float a = 1.0472 * float(i) + .3; ADD(egg(q - float3(.30 * sin(a), .26 + .30 * cos(a), .14), float3(.11, .11, .030)), 84) }
    for (int i = 0; i < 4; i++) { float a = 1.5708 * float(i) + 1.1; ADD(egg(q - float3(.16 * sin(a), .26 + .16 * cos(a), .145), float3(.085, .048, .022)), 82) }
""", ""),
    "rockinghorse": ("""
    float3 q = turny(p, .30);
    for (int i = 0; i < 2; i++) { float z = i == 0 ? -.24 : .24; float3 c = q - float3(0, .62, z); ADD(max(both(abs(length(c.xy) - 1.46) - .060, abs(c.z) - .050, .03), c.y + 1.20) * .9, 72)
      ADD(bar_(q, float3(-.38, -.04, z * .5), float3(-.52, -.74, z), .085, .070), 110) ADD(bar_(q, float3(.30, -.04, z * .5), float3(.48, -.74, z), .085, .070), 110) }
    ADD(egg(q - float3(-.04, .02, 0), float3(.56, .29, .27)), 110) ADD(bar_(q, float3(.32, .10, 0), float3(.56, .58, 0), .20, .14), 110) ADD(egg(turnz(q - float3(.70, .62, 0), -.45), float3(.30, .17, .17)), 110)
    for (int i = 0; i < 2; i++) { float z = i == 0 ? -.09 : .09; ADD(bar_(q, float3(.54, .76, z), float3(.52, .96, z), .065, .012), 110) }
    ADD(length(q - float3(.70, .68, .17)) - .045, 14)
    for (int i = 0; i < 5; i++) { float t = float(i) / 4.0; ADD(length(q - float3(.46 - .24 * t, .74 - .52 * t, .02)) - .11, 11) }
    ADD(bar_(q, float3(-.56, .10, 0), float3(-.86, -.22, .04), .070, .13), 11) ADD(box(q - float3(-.06, .29, 0), float3(.24, .065, .29), .05), 31)
""", ""),
    "chess": ("""
    float3 q = turny(turnx(p, .16), .28);
    ADD(box(q - float3(0, -.86, 0), float3(.94, .070, .46), .025), 30) for (int i = 0; i < 6; i++) { for (int j = 0; j < 3; j++) { if ((i + j) % 2 == 0) { ADD(box(q - float3(-.775 + .31 * float(i), -.785, -.30 + .30 * float(j)), float3(.150, .012, .145), .006), 11) } } }
    { float3 c = q - float3(-.40, -.62, .02); ADD(cyl(c, .34, .11, .05), 101) ADD(bar_(c, float3(0, .08, 0), float3(0, .82, 0), .25, .15), 101) ADD(cyl(c - float3(0, .92, 0), .27, .13, .03), 101) for (int i = 0; i < 4; i++) { float a = 1.5708 * float(i) + .4; ADD(box(turny(c - float3(.20 * sin(a), 1.10, .20 * cos(a)), -a), float3(.085, .085, .060), .02), 101) } }
    { float3 c = q - float3(.44, -.62, .06); ADD(cyl(c, .34, .11, .05), 102) ADD(bar_(c, float3(0, .08, 0), float3(.08, .60, 0), .23, .19), 102) ADD(bar_(c, float3(.08, .60, 0), float3(-.02, .98, 0), .19, .17), 102) ADD(bar_(c, float3(-.02, .98, 0), float3(-.38, .80, 0), .19, .11), 102)
      for (int i = 0; i < 2; i++) { float z = i == 0 ? -.10 : .10; ADD(bar_(c, float3(.02, 1.08, z), float3(.06, 1.32, z), .075, .012), 102) } ADD(length(c - float3(-.10, 1.02, .18)) - .042, 104) }
""", ""),
}
