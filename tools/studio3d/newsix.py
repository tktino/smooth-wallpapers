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
    float3 q = turny(p, .46); q.z += .22;
    ADD(bar_(q, float3(0, -.68, 0), float3(0, -.60, 0), .22, .22), 86) ADD(egg(q - float3(0, -.86, 0), float3(.50, .13, .36)), 92)
    ADD(box(q - float3(0, .18, 0), float3(.52, .80, .24), .18), 14)
    for (int i = 0; i < 3; i++) { float y = .68 - .50 * float(i); int c = i == 0 ? 106 : (i == 1 ? 104 : 108); ADD(egg(q - float3(0, y, .23), float3(.245, .220, .13)), c)
      { float3 s = q - float3(0, y + .03, .31); ADD(max(both(abs(length(s.xy) - .272) - .036, abs(s.z) - .13, .012), -s.y) * .9, 14) } }
""", ""),
    "semaphore": ("""
    float3 q = turny(p, .16); q.z += .12;
    ADD(bar_(q, float3(-.20, -.90, 0), float3(-.20, .78, 0), .16, .12), 71) ADD(length(q - float3(-.20, .88, 0)) - .15, 14) ADD(egg(q - float3(-.20, -.88, 0), float3(.48, .15, .34)), 92)
    { float3 s = turnz(q - float3(-.20, .36, .16), .52); ADD(box(s - float3(.60, 0, 0), float3(.62, .22, .055), .03), 72) ADD(box(s - float3(.96, 0, .035), float3(.095, .22, .036), .01), 71)
      ADD(box(s - float3(-.24, 0, -.02), float3(.24, .085, .045), .03), 14) ADD(egg(s - float3(-.54, 0, 0), float3(.20, .20, .08)), 104) ADD(hoop(s - float3(-.54, 0, .02), .22, .060), 14) }
    ADD(length(q - float3(-.20, .36, .24)) - .085, 13)
""", ""),
    "register": ("""
    float3 q = turny(turnx(p, .22), .34);
    ADD(box(q - float3(0, -.66, .02), float3(.80, .20, .50), .08), 111) ADD(box(q - float3(0, -.66, .54), float3(.56, .11, .022), .02), 18) ADD(length(q - float3(0, -.66, .60)) - .060, 13)
    { float body = box(q - float3(0, -.21, -.02), float3(.72, .27, .44), .06); float slope = (q.y + .40) * .69 + (q.z - .42) * .72; ADD(max(body, slope) * .9, 79) }
    for (int j = 0; j < 3; j++) { float t = .22 + .29 * float(j); for (int i = 0; i < 5; i++) { float3 c = float3(-.46 + .23 * float(i), -.40 + .46 * t + .040, .42 - .44 * t + .042); ADD(length(q - c) - .072, 71) } }
    ADD(box(q - float3(0, .36, -.24), float3(.62, .24, .20), .07), 79) ADD(box(q - float3(0, .37, -.04), float3(.48, .145, .020), .012), 14) for (int i = 0; i < 3; i++) { float3 c = q - float3(-.28 + .28 * float(i), .37, -.03); ADD(cyl(float3(c.y, c.x, c.z), .105, .105, .02), 101) }
    ADD(cyl(q - float3(0, .68, -.24), .20, .07, .03), 13) ADD(bar_(q, float3(.72, -.16, -.10), float3(.98, .26, -.02), .050, .050), 86) ADD(length(q - float3(1.00, .30, -.01)) - .11, 14)
""", ""),
    "milestone": ("""
    float3 q = turny(turnx(p, .14), .34);
    { float3 c = q - float3(-.10, .02, 0); float body = smin(box(c - float3(0, -.18, 0), float3(.44, .50, .28), .05), max(length(float2(c.x, c.y - .30)) - .44, abs(c.z) - .28), .02);
      ADD(max(body, c.y - .28), 71) ADD(max(body - .006, .28 - c.y), 72) ADD(max(body - .012, abs(c.y - .28) - .022), 14) }
    ADD(box(q - float3(-.14, .02, .29), float3(.19, .045, .012), .008), 14) ADD(push(max((q.x - .22) * .7 + abs(q.y - .02) * .72, .03 - q.x), q.z - .29, .012, .004), 14) ADD(box(q - float3(-.10, -.20, .29), float3(.23, .035, .012), .008), 14)
    ADD(box(q - float3(0, -.82, .12), float3(.96, .085, .60), .03), 116) for (int i = 0; i < 4; i++) { ADD(box(q - float3(-.66 + .44 * float(i), -.73, .52), float3(.13, .010, .045), .006), 104) }
""", ""),
    "mat": ("""
    float3 q = turny(turnx(p, .30), .30);
    { float3 r = q - float3(-.06, -.34, -.14); float3 c = float3(r.y, r.x, r.z); ADD(cyl(c, .40, .84, .08), 107) for (int i = 0; i < 3; i++) { ADD(hoop(turny(float3(r.x - .85, r.y, r.z), 1.5708), .09 + .11 * float(i), .022), 90) }
      for (int i = 0; i < 2; i++) { float x = i == 0 ? -.44 : .40; ADD(hoop(turny(float3(r.x - x, r.y, r.z), 1.5708), .41, .055), 14) } }
    { float3 b = q - float3(.40, -.44, .46); float seam = .014 * (1 - smoothstep(.0, .032, abs(b.x - .09 * sin(b.y * 7)))); ADD(length(b) - .40 + seam, 70) }
""", ""),
    "fandeck": ("""
    float3 q = p - float3(-.02, -.56, 0); q.z += .15;
    for (int i = 0; i < 6; i++) { float a = -1.05 + .42 * float(i); float3 s = turnz(q - float3(0, 0, .035 * float(i)), -a); int c = i == 0 ? 107 : (i == 1 ? 105 : (i == 2 ? 70 : (i == 3 ? 108 : (i == 4 ? 104 : 109))));
      ADD(box(s - float3(0, .66, 0), float3(.19, .76, .016), .014), 71) ADD(box(s - float3(0, 1.20, .016), float3(.17, .20, .010), .008), c) ADD(box(s - float3(0, .76, .016), float3(.17, .20, .010), .008), c) }
    ADD(length(q - float3(0, 0, .26)) - .11, 13)
""", ""),
    "yarn": ("""
    float3 c = p - float3(-.08, .02, 0);
    { float r = length(c); float3 d = c / max(r, .001); float a = dot(d, float3(.62, .77, .15)), b = dot(d, float3(-.80, .52, .30)), e = dot(d, float3(.20, -.25, .95)); float line_, lift;
      if (abs(a) < .34) { line_ = a; lift = .035; } else if (abs(b) < .42) { line_ = b; lift = .012; } else { line_ = e; lift = -.012; }
      ADD((r - .66 - lift - .034 * sqrt(abs(sin(line_ * 27)))) * .55, 72) }
    { float3 last = float3(.26, -.54, .34); for (int i = 1; i <= 16; i++) { float t = float(i) / 16.0; float3 nx = float3(.26 + .76 * t, -.54 - .30 * sin(t * 2.6) + .10 * t * t, .34 + .14 * sin(t * 3.1)); ADD(bar_(p, last, nx, .048, .048), 72) last = nx; } }
    ADD(bar_(p, float3(-.10, .00, .10), float3(-.82, .74, .36), .048, .048), 18) ADD(length(p - float3(-.85, .77, .37)) - .105, 94) ADD(bar_(p, float3(-.05, .00, .10), float3(.52, .86, .30), .048, .048), 18) ADD(length(p - float3(.54, .90, .31)) - .105, 94)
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
    { float3 s = q - float3(0, -.20, 0); ADD(egg(s, float3(.96, .46, .48)), 13) ADD(hoop(turny(s - float3(.20, 0, 0), 1.5708), .47, .032), 111) }
    ADD(box(q - float3(-.06, .30, 0), float3(.30, .20, .22), .12), 13) ADD(cyl(q - float3(-.06, .50, 0), .24, .040, .02), 111)
    ADD(bar_(q, float3(-.02, .50, 0), float3(-.02, .88, 0), .065, .065), 111) ADD(bar_(q, float3(-.02, .88, 0), float3(.22, .88, 0), .080, .080), 111) ADD(egg(q - float3(.27, .88, 0), float3(.040, .070, .070)), 20)
    for (int i = 0; i < 3; i++) { float3 c = float3(-.46 + .44 * float(i), -.16, .455 + .05 * float(i == 1)); ADD(hoop(q - c, .130, .046), 111) ADD(egg(q - c + float3(0, 0, .02), float3(.125, .125, .060)), 85) }
    { float3 s = q - float3(-1.04, -.20, 0); ADD(length(s) - .10, 111) for (int i = 0; i < 3; i++) { float3 b = turnx(s, 2.094 * float(i)); ADD(egg(b - float3(-.03, .19, 0), float3(.040, .17, .085)), 111) } }
    ADD(box(q - float3(0, -.72, 0), float3(.50, .050, .22), .025), 11) for (int i = 0; i < 2; i++) { float x = i == 0 ? -.34 : .34; ADD(bar_(q, float3(x, -.72, 0), float3(x, -.56, 0), .050, .050), 111) }
""", ""),
    "campfire": ("""
    float3 q = turnx(p, .16);
    for (int i = 0; i < 3; i++) { float3 foot = i == 0 ? float3(-.90, -.86, .10) : (i == 1 ? float3(.90, -.86, .10) : float3(.0, -.70, -.62)); ADD(bar_(q, foot, float3(0, .86, 0) + (float3(0, .86, 0) - foot) * .07, .052, .052), 18) }
    ADD(hoop(q - float3(0, .80, 0), .090, .034), 14) ADD(bar_(q, float3(0, .74, 0), float3(0, .50, 0), .020, .020), 14)
    ADD(hoop(q - float3(0, .26, .04), .24, .028), 14)
    { float3 k = q - float3(0, .06, .04); ADD(egg(k, float3(.34, .29, .34)), 87) ADD(egg(k - float3(0, .26, 0), float3(.19, .08, .19)), 87) ADD(length(k - float3(0, .36, 0)) - .060, 13) ADD(bar_(k, float3(.22, -.04, .16), float3(.46, .20, .34), .085, .048), 87) }
    for (int i = 0; i < 3; i++) { float3 a = float3(i == 0 ? -.52 : (i == 1 ? .52 : -.10), -.84, i == 2 ? -.20 : .22); ADD(bar_(q, a, float3(-a.x * .7, -.74, -a.z * .4 + .10), .085, .085), 11) }
    for (int i = 0; i < 3; i++) { float x = -.25 + .25 * float(i); float top = i == 1 ? -.24 : -.38; float lean = i == 0 ? -.08 : (i == 2 ? .08 : .03); ADD(bar_(q, float3(x, -.64, .22), float3(x + lean, top, .22), .135, .006), 109) ADD(egg(q - float3(x, -.66, .24), float3(.135, .12, .12)), 109) ADD(bar_(q, float3(x, -.68, .36), float3(x + lean * .5, top - .14, .34), .070, .004), 24) }
""", ""),
    "bridge": ("""
    float3 q = turny(turnx(p, .26), .26);
    { float top = .30 - .26 * q.x * q.x; float body = max(max(abs(q.x) - .96, q.y - top), -(q.y + .56)); float arch = length(float2(q.x, (q.y + .62) * 1.05)) - .56; ADD(max(max(body, -arch), abs(q.z) - .30) * .7, 110)
      ADD(max(abs(arch) - .055, max(abs(q.z) - .33, -(q.y + .56))) * .8, 92) }
    for (int i = 0; i < 2; i++) { float z = i == 0 ? -.27 : .27; for (int j = 0; j < 9; j++) { float x = -.90 + .225 * float(j); float top = .30 - .26 * x * x; ADD(box(q - float3(x, top + .075, z), float3(.090, .085, .055), .03), 101) } }
    ADD(box(q - float3(0, -.70, .04), float3(1.06, .085, .58), .06), 105)
    for (int k = 0; k < 2; k++) { for (int i = 0; i < 12; i++) { float x0 = -.60 + .10 * float(i) + .12 * float(k), x1 = x0 + .10; float z = .40 + .14 * float(k); ADD(bar_(q, float3(x0, -.61, z + .035 * sin(x0 * 11)), float3(x1, -.61, z + .035 * sin(x1 * 11)), .022, .022), 71) } }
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
    { float3 c = q - float3(0, .30, 0); float squash = c.y < 0 ? 1.0 - .34 * smoothstep(0.0, -.62, c.y) : 1.0; float d = (length(float3(c.x / squash, c.y, c.z / squash)) - .64) * squash * .8; float a = fract(atan2(c.x, c.z) * 1.27324); if (a < .5) { ADD(d, 104) } else { ADD(d, 31) } }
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
