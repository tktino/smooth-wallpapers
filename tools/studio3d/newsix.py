"""The new look, twenty more: real things with material and light, each for one app.
A thing: (shape, look). Materials are those of the batches before; no shape writes to a part of a point."""
from newfive import STUFF

THINGS = {
    "brayer": ("""
    float3 q = turny(turnx(p, .22), .34);
    ADD(box(q - float3(0, -.82, .06), float3(.90, .070, .50), .03), 86) ADD(box(q - float3(-.14, -.74, .06), float3(.62, .012, .42), .01), 87)
    { float3 r = q - float3(-.08, -.40, .08); ADD(cyl(float3(r.y, r.x, r.z), .34, .58, .06), 14) ADD(cyl(float3(r.y, abs(r.x) - .62, r.z), .10, .05, .02), 13) }
    for (int i = 0; i < 2; i++) { float x = i == 0 ? -.78 : .62; ADD(bar_(q, float3(x, -.40, .08), float3(x, .16, .08), .070, .070), 86) ADD(bar_(q, float3(x, .16, .08), float3(-.08, .32, .08), .070, .070), 86) }
    ADD(bar_(q, float3(-.08, .32, .08), float3(.30, .60, .08), .080, .080), 86) ADD(bar_(q, float3(.30, .60, .08), float3(.66, .86, .08), .160, .180), 18)
""", ""),
    "chest": ("""
    float3 q = turny(turnx(p, .24), .42);
    ADD(box(q - float3(0, -.36, 0), float3(.82, .40, .46), .05), 18)
    { float3 r = q - float3(0, .06, 0); float dome = max(length(float2(r.y * 1.25, r.z)) - .47, abs(r.x) - .82); ADD(max(dome, -r.y) * .8, 18) }
    for (int i = 0; i < 2; i++) { float x = i == 0 ? -.52 : .52; ADD(box(q - float3(x, -.36, 0), float3(.075, .42, .48), .02), 14) ADD(max(max(length(float2((q.y - .06) * 1.25, q.z)) - .49, abs(q.x - x) - .075), -(q.y - .06)) * .8, 14)
      for (int j = 0; j < 3; j++) { ADD(length(q - float3(x, -.66 + .28 * float(j), .50)) - .042, 86) } }
    ADD(box(q - float3(0, .06, .02), float3(.84, .040, .48), .02), 14) ADD(box(q - float3(0, -.08, .49), float3(.15, .17, .035), .025), 13) ADD(length(q - float3(0, -.08, .53)) - .045, 14)
    for (int i = 0; i < 2; i++) { float x = i == 0 ? -.86 : .86; ADD(hoop(turny(q - float3(x, -.26, 0), 1.5708), .14, .040), 14) }
""", ""),
    "pincushion": ("""
    float3 q = turnx(p, .34);
    { float a = atan2(q.x, q.z); float rib = .045 * abs(sin(a * 4)); ADD((egg(q - float3(0, -.20, 0), float3(.82, .52, .82)) + rib * smoothstep(.15, .5, length(q.xz))) * .7, 70) }
    ADD(egg(q - float3(0, -.66, 0), float3(.60, .14, .60)), 18) ADD(length(q - float3(0, .28, 0)) - .10, 70)
    for (int i = 0; i < 6; i++) { float a = 1.0472 * float(i) + .4; float r = .34 + .10 * float(i % 2); float3 foot = float3(r * sin(a), .16, r * cos(a)); float3 top = foot + float3(.26 * sin(a), .46 + .14 * float(i % 3), .26 * cos(a)); ADD(bar_(q, foot, top, .024, .024), 86)
      int c = i % 3 == 0 ? 71 : (i % 3 == 1 ? 94 : 107); ADD(length(q - top) - .135, c) }
""", ""),
    "trafficlight": ("""
    float3 q = turny(p, .46);
    ADD(bar_(q, float3(0, -.90, 0), float3(0, -.40, 0), .11, .11), 86) ADD(egg(q - float3(0, -.90, 0), float3(.36, .11, .30)), 92)
    ADD(box(q - float3(0, .22, 0), float3(.34, .70, .24), .14), 14)
    for (int i = 0; i < 3; i++) { float y = .66 - .43 * float(i); int c = i == 0 ? 106 : (i == 1 ? 104 : 108); ADD(egg(q - float3(0, y, .23), float3(.180, .180, .11)), c)
      { float3 s = q - float3(0, y + .03, .30); ADD(max(both(abs(length(s.xy) - .215) - .030, abs(s.z) - .12, .012), -s.y) * .9, 14) } }
""", ""),
    "semaphore": ("""
    float3 q = turny(p, .20); q.z += .12;
    ADD(bar_(q, float3(-.30, -.92, 0), float3(-.30, .80, 0), .12, .095), 71) ADD(length(q - float3(-.30, .88, 0)) - .12, 14) ADD(egg(q - float3(-.30, -.90, 0), float3(.40, .13, .30)), 92)
    { float3 s = turnz(q - float3(-.30, .52, .13), .52); ADD(box(s - float3(.56, 0, 0), float3(.56, .17, .050), .025), 72) ADD(box(s - float3(.86, 0, .03), float3(.085, .17, .035), .01), 71) }
    ADD(box(q - float3(-.56, .46, .10), float3(.20, .22, .09), .07), 14) ADD(egg(q - float3(-.60, .55, .19), float3(.085, .085, .05)), 106) ADD(egg(q - float3(-.60, .36, .19), float3(.085, .085, .05)), 108)
    ADD(bar_(q, float3(-.52, .30, .06), float3(-.52, -.56, .10), .028, .028), 86) ADD(box(q - float3(-.54, -.62, .10), float3(.18, .060, .060), .025), 14)
    for (int i = 0; i < 4; i++) { ADD(box(q - float3(-.30, -.62 + .20 * float(i), .13), float3(.14, .024, .024), .012), 14) }
""", ""),
    "register": ("""
    float3 q = turny(turnx(p, .22), .34);
    ADD(box(q - float3(0, -.66, .02), float3(.80, .20, .50), .08), 111) ADD(box(q - float3(0, -.66, .54), float3(.56, .11, .022), .02), 18) ADD(length(q - float3(0, -.66, .60)) - .060, 13)
    ADD(box(q - float3(0, -.20, -.10), float3(.72, .28, .34), .16), 13)
    for (int j = 0; j < 3; j++) { for (int i = 0; i < 5; i++) { float3 c = float3(-.46 + .23 * float(i), -.34 + .17 * float(j), .40 - .12 * float(j)); ADD(egg(q - c, float3(.082, .050, .082)), 71) ADD(bar_(q, c + float3(0, -.01, 0), c + float3(0, -.08, -.04), .024, .024), 86) } }
    ADD(box(q - float3(0, .36, -.24), float3(.62, .24, .20), .07), 13) ADD(box(q - float3(0, .38, -.03), float3(.46, .14, .016), .01), 10) for (int i = 0; i < 3; i++) { ADD(box(q - float3(-.22 + .22 * float(i), .38, -.005), float3(.060, .085, .006), .004), 14) }
    ADD(cyl(q - float3(0, .68, -.24), .20, .07, .03), 111) ADD(bar_(q, float3(.72, -.16, -.10), float3(.98, .26, -.02), .050, .050), 86) ADD(length(q - float3(1.00, .30, -.01)) - .11, 14)
""", ""),
    "milestone": ("""
    float3 q = turny(p, .30);
    { float3 s = q - float3(0, -.08, 0); float body = smin(box(s - float3(0, -.18, 0), float3(.48, .50, .26), .06), max(length(float2(s.x, s.y - .30)) - .48, abs(s.z) - .26), .02); ADD((body + .020 * noise(q * 11)) * .7, 92) }
    ADD(box(q - float3(0, .06, .27), float3(.32, .24, .016), .02), 71) ADD(box(q - float3(-.04, .10, .292), float3(.17, .036, .008), .006), 14) ADD(push(max((q.x - .28) * .7 + abs(q.y - .10) * .72, .12 - q.x), q.z - .292, .008, .004), 14) ADD(box(q - float3(0, -.07, .292), float3(.21, .028, .008), .006), 14)
    ADD(box(q - float3(0, .50, .02), float3(.49, .050, .27), .03), 72)
    ADD(egg(q - float3(0, -.80, 0), float3(.88, .16, .52)), 82) for (int i = 0; i < 11; i++) { float x = -.66 + .13 * float(i); float z = .30 + .10 * sin(float(i) * 2.1); ADD(bar_(q, float3(x, -.74, z), float3(x + .08 * sin(float(i) * 1.7), -.46 - .08 * sin(float(i) * 3.3), z), .040, .008), 82) }
    ADD(length(q - float3(-.52, -.60, .36)) - .075, 71) ADD(length(q - float3(.54, -.64, .34)) - .065, 94)
""", ""),
    "mat": ("""
    float3 q = turny(turnx(p, .30), .30);
    { float3 r = q - float3(-.06, -.34, -.14); float3 c = float3(r.y, r.x, r.z); ADD(cyl(c, .40, .84, .08), 107) for (int i = 0; i < 3; i++) { ADD(hoop(turny(float3(r.x - .85, r.y, r.z), 1.5708), .09 + .11 * float(i), .022), 90) }
      for (int i = 0; i < 2; i++) { float x = i == 0 ? -.44 : .40; ADD(hoop(turny(float3(r.x - x, r.y, r.z), 1.5708), .41, .055), 14) } }
    { float3 b = q - float3(.40, -.44, .46); float seam = .012 * (1 - smoothstep(.0, .03, abs(b.y - .10 * sin(atan2(b.x, b.z) * 2)))); ADD(length(b) - .40 + seam, 70) }
""", ""),
    "fandeck": ("""
    float3 q = p - float3(-.02, -.56, 0); q.z += .15;
    for (int i = 0; i < 6; i++) { float a = -1.05 + .42 * float(i); float3 s = turnz(q - float3(0, 0, .035 * float(i)), -a); int c = i == 0 ? 107 : (i == 1 ? 105 : (i == 2 ? 70 : (i == 3 ? 108 : (i == 4 ? 104 : 109))));
      ADD(box(s - float3(0, .66, 0), float3(.19, .76, .016), .014), 71) ADD(box(s - float3(0, 1.20, .016), float3(.17, .20, .010), .008), c) ADD(box(s - float3(0, .76, .016), float3(.17, .20, .010), .008), c) }
    ADD(length(q - float3(0, 0, .26)) - .11, 13)
""", ""),
    "yarn": ("""
    float3 c = p - float3(-.08, .02, 0);
    { float r = length(c); float3 d = c / max(r, .001); float a = abs(sin(dot(d, float3(.80, .55, .20)) * 30)), b = abs(sin(dot(d, float3(-.30, .60, .74)) * 30)); float wrap = fract(noise(d * 2.1) * 2.0) < .5 ? a : b; ADD((r - .68 - .030 * wrap) * .6, 72) }
    { float3 last = float3(.34, -.50, .40); for (int i = 1; i <= 8; i++) { float t = float(i) / 8.0; float3 nx = float3(.34 + .66 * t, -.50 - .30 * sin(t * 3.0) - .16 * t, .40 + .10 * sin(t * 6.0)); ADD(bar_(p, last, nx, .045, .045), 72) last = nx; } }
    ADD(bar_(p, float3(-.82, .66, .38), float3(.56, -.20, .74), .045, .045), 18) ADD(length(p - float3(-.86, .69, .37)) - .095, 94) ADD(bar_(p, float3(.62, .74, .24), float3(-.38, -.30, .72), .045, .045), 18) ADD(length(p - float3(.66, .78, .23)) - .095, 94)
""", ""),
    "press": ("""
    float3 q = turny(turnx(p, .18), .30);
    ADD(box(q - float3(0, -.74, 0), float3(.80, .13, .48), .05), 11) ADD(box(q - float3(0, -.54, 0), float3(.58, .065, .36), .012), 10) ADD(box(q - float3(0, -.45, 0), float3(.52, .024, .32), .008), 71) ADD(box(q - float3(0, -.34, 0), float3(.66, .095, .42), .035), 18)
    for (int i = 0; i < 2; i++) { float x = i == 0 ? -.74 : .74; ADD(bar_(q, float3(x, -.70, 0), float3(x, .42, 0), .085, .085), 114) }
    ADD(box(q - float3(0, .42, 0), float3(.84, .12, .17), .07), 114)
    ADD(cyl(q - float3(0, .10, 0), .11, .36, .02), 86) for (int i = 0; i < 6; i++) { ADD(ringy(q - float3(0, -.16 + .10 * float(i), 0), .112, .022), 86) }
    ADD(bar_(q, float3(-.56, .74, .06), float3(.56, .74, .06), .070, .070), 13) ADD(length(q - float3(-.60, .74, .06)) - .12, 72) ADD(length(q - float3(.60, .74, .06)) - .12, 72) ADD(cyl(q - float3(0, .66, 0), .14, .11, .04), 13)
""", ""),
    "pegboard": ("""
    float3 q = turny(turnx(p, .52), .26);
    ADD(box(q, float3(.90, .72, .10), .08), 18) ADD(box(q - float3(0, 0, .09), float3(.80, .62, .03), .03), 71)
    for (int i = 0; i < 6; i++) { for (int j = 0; j < 5; j++) { float3 c = float3(-.60 + .24 * float(i), -.44 + .22 * float(j), .17); int dx = i - 2, dy = j - 2; int m_ = (dx * dx + dy * dy) < 2 ? 104 : ((dx * dx + dy * dy) < 5 ? 106 : (j < 2 ? 108 : 105));
      if (!(i == 5 && j == 4)) { ADD(egg(q - c, float3(.095, .090, .085)), m_) } } }
    { float3 c = q - float3(.74, .66, .36); ADD(egg(c, float3(.095, .090, .085)), 105) ADD(bar_(c, float3(0, 0, -.02), float3(.02, -.02, -.16), .035, .035), 105) }
""", ""),
    "vise": ("""
    float3 q = turny(turnx(p, .22), .50);
    ADD(box(q - float3(0, -.80, 0), float3(.70, .12, .40), .06), 114) ADD(box(q - float3(-.10, -.52, 0), float3(.34, .24, .28), .09), 114)
    ADD(box(q - float3(-.42, -.10, 0), float3(.17, .36, .38), .06), 114) ADD(box(q - float3(.24, -.10, 0), float3(.17, .36, .38), .06), 114)
    ADD(box(q - float3(-.42, .34, 0), float3(.19, .10, .42), .03), 86) ADD(box(q - float3(.24, .34, 0), float3(.19, .10, .42), .03), 86)
    ADD(box(q - float3(-.09, .40, 0), float3(.14, .17, .24), .03), 18)
    { float3 r = q - float3(.64, -.22, 0); ADD(cyl(float3(r.y, r.x, r.z), .15, .24, .03), 86) for (int i = 0; i < 3; i++) { ADD(hoop(turny(r - float3(-.14 + .11 * float(i), 0, 0), 1.5708), .152, .025), 86) } }
    ADD(bar_(q, float3(.90, .22, .10), float3(.90, -.66, -.10), .060, .060), 13) ADD(length(q - float3(.90, .24, .10)) - .12, 72) ADD(length(q - float3(.90, -.68, -.10)) - .12, 72)
""", ""),
    "submarine": ("""
    float3 q = turny(p, .28);
    { float3 s = q - float3(0, -.20, 0); ADD(egg(s, float3(.96, .46, .48)), 13) ADD(hoop(turny(s - float3(-.02, 0, 0), 1.5708), .47, .035), 111) }
    ADD(box(q - float3(-.06, .30, 0), float3(.30, .20, .22), .12), 13) ADD(cyl(q - float3(-.06, .50, 0), .24, .040, .02), 111)
    ADD(bar_(q, float3(-.02, .50, 0), float3(-.02, .88, 0), .065, .065), 111) ADD(bar_(q, float3(-.02, .88, 0), float3(.22, .88, 0), .080, .080), 111) ADD(egg(q - float3(.27, .88, 0), float3(.040, .070, .070)), 20)
    for (int i = 0; i < 3; i++) { float3 c = float3(-.46 + .44 * float(i), -.16, .46 - .05 * float(i == 0 || i == 2)); ADD(hoop(q - c, .135, .042), 111) ADD(egg(q - c + float3(0, 0, .02), float3(.125, .125, .060)), 85) }
    { float3 s = q - float3(-1.04, -.20, 0); ADD(length(s) - .10, 111) for (int i = 0; i < 3; i++) { float3 b = turnx(s, 2.094 * float(i)); ADD(egg(b - float3(-.03, .19, 0), float3(.040, .17, .085)), 111) } }
    ADD(box(q - float3(0, -.72, 0), float3(.50, .050, .22), .025), 11) for (int i = 0; i < 2; i++) { float x = i == 0 ? -.34 : .34; ADD(bar_(q, float3(x, -.72, 0), float3(x, -.56, 0), .050, .050), 111) }
""", ""),
    "campfire": ("""
    float3 q = turnx(p, .16);
    for (int i = 0; i < 3; i++) { float a = 2.094 * float(i) + .55; ADD(bar_(q, float3(.82 * sin(a), -.86, .52 * cos(a)), float3(-.06 * sin(a), .88, -.06 * cos(a)), .050, .050), 18) }
    ADD(hoop(q - float3(0, .78, 0), .085, .030), 14) ADD(bar_(q, float3(0, .72, 0), float3(0, .42, 0), .018, .018), 14)
    ADD(hoop(q - float3(0, .14, 0), .30, .028), 14)
    { float3 k = q - float3(0, -.08, .02); ADD(egg(k, float3(.46, .36, .42)), 87) ADD(egg(k - float3(0, .32, 0), float3(.24, .09, .22)), 87) ADD(length(k - float3(0, .43, 0)) - .065, 13) ADD(bar_(k, float3(.36, -.04, 0), float3(.72, .22, .06), .095, .055), 87) }
    for (int i = 0; i < 3; i++) { float a = 2.094 * float(i); ADD(bar_(q, float3(.44 * sin(a), -.84, .30 * cos(a)), float3(-.30 * sin(a), -.72, -.20 * cos(a)), .085, .085), 11) }
    for (int i = 0; i < 3; i++) { float x = -.18 + .18 * float(i); float tall = i == 1 ? .24 : .16; ADD(egg(q - float3(x, -.68 + tall * .6, .18), float3(.095, tall, .09)), 24) }
""", ""),
    "bridge": ("""
    float3 q = turny(turnx(p, .26), .26);
    { float top = .30 - .26 * q.x * q.x; float body = max(max(abs(q.x) - .96, q.y - top), -(q.y + .56)); float arch = length(float2(q.x, (q.y + .62) * 1.05)) - .56; ADD(max(max(body, -arch), abs(q.z) - .30) * .7, 92)
      ADD(max(abs(arch) - .055, max(abs(q.z) - .33, -(q.y + .56))) * .8, 10) }
    for (int i = 0; i < 2; i++) { float z = i == 0 ? -.27 : .27; for (int j = 0; j < 9; j++) { float x = -.90 + .225 * float(j); float top = .30 - .26 * x * x; ADD(box(q - float3(x, top + .075, z), float3(.090, .085, .055), .03), 10) } }
    ADD(box(q - float3(0, -.70, .04), float3(1.06, .085, .58), .06), 105)
    for (int i = 0; i < 5; i++) { float3 c = float3(-.64 + .32 * float(i), -.60, .46 - .06 * float(i % 2)); ADD(box(q - c, float3(.10, .012, .016), .008), 71) }
    ADD(egg(q - float3(-.92, -.44, .30), float3(.22, .22, .20)), 82) ADD(egg(q - float3(.92, -.46, .28), float3(.20, .19, .18)), 82)
""", ""),
    "orangenet": ("""
    for (int i = 0; i < 6; i++) { float3 c = i < 3 ? float3(-.46 + .46 * float(i), -.56 - .06 * float(i == 1), .08 * float(i == 1)) : (i < 5 ? float3(-.24 + .48 * float(i - 3), -.18, .06) : float3(.02, .20, .02));
      ADD(length(p - c) - .275, 109) ADD(length(p - c - float3(.02, .02, .272)) - .030, 82) }
    { float3 s = p - float3(0, -.24, .06); float e = egg(s, float3(.80, .66, .42)); float a = abs(fract((s.x + s.y) * 3.3) - .5), b = abs(fract((s.x - s.y) * 3.3) - .5); float cord = max(abs(e) - .018, (min(.5 - a, .5 - b) - .055) * .2); ADD(max(cord, s.y - .30) * .6, 35) }
    ADD(ringy(p - float3(0, .06, .06), .72, .030), 35)
    ADD(hoop(p - float3(0, .52, .06), .34, .060), 35) ADD(bar_(p, float3(-.68, .06, .06), float3(-.28, .34, .06), .045, .045), 35) ADD(bar_(p, float3(.68, .06, .06), float3(.28, .34, .06), .045, .045), 35)
""", ""),
    "gumball": ("""
    float3 q = turny(turnx(p, .14), .26);
    ADD(cyl(q - float3(0, -.82, 0), .52, .075, .04), 87) ADD(box(q - float3(0, -.50, 0), float3(.36, .26, .34), .09), 87) ADD(cyl(q - float3(0, -.18, 0), .44, .070, .03), 13)
    ADD(box(q - float3(0, -.60, .36), float3(.14, .10, .045), .025), 14) ADD(length(q - float3(.16, -.36, .36)) - .085, 86) ADD(box(q - float3(.16, -.36, .44), float3(.070, .022, .016), .01), 86)
    for (int i = 0; i < 22; i++) { float t = float(i); float a = 2.39996 * t; float y = -.02 + .034 * t; float r = sqrt(max(.24 - (y - .34) * (y - .34), .0)) * .92; int c = i % 5 == 0 ? 106 : (i % 5 == 1 ? 104 : (i % 5 == 2 ? 105 : (i % 5 == 3 ? 71 : 107))); ADD(length(q - float3(r * sin(a), y, r * cos(a))) - .125, c) }
    ADD(hoop(q - float3(0, .34, 0), .60, .022), 86) ADD(ringy(q - float3(0, .34, 0), .60, .018), 86)
    ADD(cyl(q - float3(0, .92, 0), .22, .060, .03), 13) ADD(length(q - float3(0, 1.02, 0)) - .075, 87)
""", ""),
    "balloon": ("""
    float3 q = turny(p, .24);
    { float3 c = q - float3(0, .30, 0); float squash = c.y < 0 ? 1.0 - .34 * smoothstep(0.0, -.62, c.y) : 1.0; float d = (length(float3(c.x / squash, c.y, c.z / squash)) - .64) * squash * .8; float a = fract(atan2(c.x, c.z) * 1.27324); if (a < .5) { ADD(d, 72) } else { ADD(d, 71) } }
    ADD(ringy(q - float3(0, -.33, 0), .18, .045), 13)
    for (int i = 0; i < 4; i++) { float a = 1.5708 * float(i) + .78; ADD(bar_(q, float3(.18 * sin(a), -.33, .18 * cos(a)), float3(.20 * sin(a), -.64, .20 * cos(a)), .018, .018), 35) }
    ADD(box(q - float3(0, -.79, 0), float3(.24, .15, .22), .05), 80) ADD(ringy(q - float3(0, -.65, 0), .24, .040), 102)
""", ""),
    "handtruck": ("""
    float3 q = turny(p, .44); q.z += .10;
    for (int i = 0; i < 2; i++) { float z = i == 0 ? -.34 : .34; ADD(bar_(q, float3(-.36, -.74, z), float3(-.62, .86, z), .075, .075), 114) ADD(bar_(q, float3(-.62, .86, z), float3(-.86, .84, z), .085, .085), 14)
      float3 w_ = q - float3(-.46, -.70, z * 1.55); ADD(hoop(w_, .17, .090), 113) ADD(length(w_) - .085, 86) }
    ADD(box(q - float3(.02, -.82, 0), float3(.42, .055, .42), .02), 114) ADD(bar_(q, float3(-.54, .36, -.34), float3(-.54, .36, .34), .040, .040), 114)
    ADD(box(q - float3(.04, -.44, 0), float3(.36, .32, .36), .05), 30) ADD(box(q - float3(.04, -.44, 0), float3(.37, .33, .050), .01), 35)
    ADD(box(turnz(q - float3(-.08, .14, 0), .10), float3(.30, .25, .31), .05), 30) ADD(box(turnz(q - float3(-.08, .14, 0), .10), float3(.050, .26, .32), .01), 35)
    ADD(box(turnz(q - float3(-.20, .58, 0), .17), float3(.21, .18, .24), .05), 70)
""", ""),
}
