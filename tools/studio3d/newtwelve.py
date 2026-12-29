"""The new look, twenty more: real things with material and light, each for one app.
A thing: (shape, look). Materials are those of the batches before; no shape writes to a part of a point."""
from newfive import STUFF

THINGS = {
    "stapler": ("""
    float3 q = turny(turnx(p, .26), .52);
    ADD(box(q - float3(0, -.56, 0), float3(.94, .10, .28), .09), 14) ADD(box(q - float3(.50, -.43, 0), float3(.20, .030, .17), .012), 86)
    ADD(box(q - float3(-.72, -.30, 0), float3(.17, .20, .26), .10), 105)
    { float3 c = turnz(q - float3(-.72, -.14, 0), .24) - float3(.78, .06, 0); ADD(box(c, float3(.86, .17, .27), .15), 105) ADD(box(c - float3(.04, -.19, 0), float3(.78, .045, .17), .02), 86) }
    ADD(length(q - float3(-.72, -.20, .28)) - .075, 86)
""", ""),
    "pricegun": ("""
    float3 q = turny(p, .28);
    ADD(box(q - float3(-.06, .18, 0), float3(.58, .27, .22), .14), 109)
    ADD(bar_(q, float3(.12, .00, 0), float3(.44, -.74, 0), .17, .15), 109) ADD(bar_(q, float3(-.14, -.04, 0), float3(.02, -.52, 0), .065, .055), 14)
    { float3 c = q - float3(-.18, .66, 0); ADD(cyl(float3(c.y, c.x, c.z), .32, .12, .04), 10) ADD(cyl(float3(c.y, c.x, c.z), .09, .15, .02), 14) }
    ADD(box(q - float3(-.70, .02, 0), float3(.13, .13, .18), .04), 14)
    { float3 c = turnz(q - float3(-.74, -.46, .16), .28); float tag = max(box(c, float3(.19, .27, .022), .012), (c.y - .27 + abs(c.x) * .9) * .7); ADD(tag, 104) ADD(box(c - float3(0, -.08, .03), float3(.11, .030, .008), .004), 14) ADD(box(c - float3(0, .04, .03), float3(.11, .030, .008), .004), 14) }
""", ""),
    "magnifier": ("""
    float3 q = turny(turnx(p, .08), .22);
    { float3 c = q - float3(-.22, .24, 0); ADD(hoop(c, .60, .105), 13) ADD(egg(c, float3(.54, .54, .075)), 31) ADD(bar_(c, float3(-.26, .10, .09), float3(-.06, .32, .09), .040, .025), 71) }
    ADD(bar_(q, float3(.24, -.22, 0), float3(.38, -.36, 0), .095, .095), 13) ADD(bar_(q, float3(.38, -.36, 0), float3(.82, -.82, 0), .155, .140), 37)
""", ""),
    "rotaryphone": ("""
    float3 q = turny(turnx(p, .30), .26);
    ADD(box(q - float3(0, -.46, 0), float3(.72, .34, .46), .24), 72)
    { float3 c = turnx(q - float3(0, -.30, .54), .40); ADD(cyl(float3(c.x, c.z, c.y), .34, .070, .03), 71) for (int i = 0; i < 8; i++) { float a = .6981 * float(i) + .6; ADD(length(c - float3(.23 * sin(a), .23 * cos(a), .075)) - .052, 14) } ADD(length(c - float3(0, 0, .07)) - .085, 13) }
    for (int i = 0; i < 2; i++) { float x = i == 0 ? -.34 : .34; ADD(bar_(q, float3(x, -.14, -.06), float3(x, .16, -.06), .085, .085), 13) }
    ADD(bar_(q, float3(-.60, .32, -.06), float3(.60, .32, -.06), .105, .105), 72) for (int i = 0; i < 2; i++) { float x = i == 0 ? -.72 : .72; ADD(egg(q - float3(x, .24, -.06), float3(.22, .19, .22)), 72) }
""", ""),
    "palette": ("""
    float3 q = turny(turnx(p, -.14), .22);
    { float3 c = q - float3(-.06, -.06, 0); float board = max(egg(c, float3(.90, .74, .14)), abs(c.z) - .075); board = max(board, .15 - length(c.xy - float2(.40, -.26))); ADD(board * .8, 18) }
    for (int i = 0; i < 5; i++) { float a = -1.75 + .72 * float(i); int k = i == 0 ? 72 : (i == 1 ? 109 : (i == 2 ? 104 : (i == 3 ? 108 : 105))); ADD(egg(q - float3(-.06 + .56 * sin(a), -.06 + .44 * cos(a), .09), float3(.155, .135, .065)), k) }
    ADD(bar_(q, float3(-.30, -.62, .26), float3(.56, .30, .24), .050, .040), 37) ADD(bar_(q, float3(.56, .30, .24), float3(.70, .45, .24), .055, .055), 86) ADD(bar_(q, float3(.70, .45, .24), float3(.92, .70, .24), .085, .010), 105)
""", ""),
    "shoebox": ("""
    float3 q = turny(turnx(p, .34), .42);
    ADD(box(q - float3(0, -.40, 0), float3(.78, .34, .46), .04), 79)
    { float3 c = turnx(q - float3(0, .06, -.50), -1.15) - float3(0, .0, .48); ADD(box(c, float3(.81, .075, .49), .03), 79) }
    ADD(box(q - float3(0, -.07, 0), float3(.72, .030, .40), .015), 10)
    ADD(box(q - float3(.06, -.01, .08), float3(.60, .060, .24), .05), 71)
    ADD(egg(q - float3(.28, .12, .08), float3(.42, .17, .23)), 106) ADD(egg(q - float3(-.28, .22, .08), float3(.27, .27, .22)), 106) ADD(egg(q - float3(-.30, .45, .10), float3(.17, .060, .14)), 14)
    for (int i = 0; i < 3; i++) { float x = -.04 + .17 * float(i); float y = .33 - .045 * float(i); ADD(bar_(q, float3(x, y, -.04), float3(x + .15, y - .02, .26), .024, .024), 71) ADD(bar_(q, float3(x + .15, y - .02, -.04), float3(x, y, .26), .024, .024), 71) }
    ADD(box(q - float3(0, -.40, .475), float3(.22, .13, .012), .006), 10)
""", ""),
    "remote": ("""
    float3 q = turnz(turny(turnx(p, .30), .24), .36);
    ADD(box(q, float3(.36, .94, .13), .12), 19)
    ADD(length(q - float3(.14, .70, .15)) - .085, 72)
    ADD(hoop(q - float3(0, .26, .15), .21, .050), 71) ADD(length(q - float3(0, .26, .14)) - .095, 104)
    for (int j = 0; j < 3; j++) { for (int i = 0; i < 3; i++) { ADD(length(q - float3(-.19 + .19 * float(i), -.16 - .20 * float(j), .14)) - .065, 71) } }
    ADD(box(q - float3(0, -.78, .15), float3(.20, .055, .030), .025), 79)
""", ""),
    "meetingtable": ("""
    float3 q = turny(turnx(p, .56), .24);
    ADD(cyl(q - float3(0, -.20, 0), .62, .070, .035), 18) ADD(cyl(q - float3(0, -.54, 0), .11, .30, .03), 11) ADD(cyl(q - float3(0, -.84, 0), .34, .050, .025), 11)
    for (int i = 0; i < 4; i++) { float a = 1.5708 * float(i) + .55; float3 c = turny(q - float3(.90 * sin(a), 0, .90 * cos(a)), -a); int k = i == 0 ? 72 : (i == 1 ? 104 : (i == 2 ? 105 : 108));
      ADD(box(c - float3(0, -.40, 0), float3(.20, .060, .19), .045), k) ADD(box(c - float3(0, -.08, .19), float3(.20, .25, .055), .045), k) ADD(cyl(c - float3(0, -.66, 0), .045, .23, .015), 86) }
    ADD(box(q - float3(-.12, -.115, .10), float3(.20, .012, .15), .006), 10) ADD(cyl(q - float3(.24, -.05, -.10), .095, .085, .025), 71)
""", ""),
    "rocket": ("""
    float3 q = turnz(turny(p, .28), -.52);
    ADD(egg(q - float3(0, .06, 0), float3(.38, .88, .38)), 71)
    ADD(max(egg(q - float3(0, .06, 0), float3(.395, .895, .395)), .56 - q.y), 72)
    { float3 c = q - float3(0, .20, .34); ADD(cyl(float3(c.x, c.z, c.y), .18, .065, .025), 86) ADD(egg(c - float3(0, 0, .05), float3(.125, .125, .050)), 20) }
    for (int i = 0; i < 3; i++) { float a = 2.0944 * float(i) + 1.5708; float3 c = turny(q, -a); ADD(bar_(c, float3(0, -.34, .30), float3(0, -.82, .60), .110, .075), 72) }
    ADD(cyl(q - float3(0, -.80, 0), .19, .080, .03), 86) ADD(bar_(q, float3(0, -.90, 0), float3(0, -1.20, 0), .16, .015), 109) ADD(bar_(q, float3(0, -.90, .06), float3(0, -1.08, .06), .09, .012), 104)
""", ""),
    "ringlight": ("""
    float3 q = turny(turnx(p, .08), .26);
    ADD(hoop(q - float3(0, .34, 0), .56, .135), 85) ADD(hoop(q - float3(0, .34, -.07), .56, .140), 14)
    ADD(box(q - float3(0, .34, 0), float3(.17, .29, .045), .035), 14) ADD(box(q - float3(0, .34, .050), float3(.13, .23, .008), .006), 20)
    ADD(bar_(q, float3(0, -.34, -.04), float3(0, -.62, -.04), .055, .055), 86)
    for (int i = 0; i < 3; i++) { float a = 2.0944 * float(i); ADD(bar_(q, float3(0, -.60, -.04), float3(.56 * sin(a), -.96, .46 * cos(a)), .050, .045), 14) }
""", ""),
    "bicycle": ("""
    float3 q = turny(turnx(p, .10), .22);
    for (int i = 0; i < 2; i++) { float x = i == 0 ? -.62 : .62; float3 c = q - float3(x, -.36, 0); ADD(hoop(c, .42, .055), 14) ADD(hoop(c, .36, .018), 86) ADD(length(c) - .070, 86) for (int j = 0; j < 4; j++) { float a = .7854 * float(j); ADD(bar_(c, float3(-.36 * sin(a), -.36 * cos(a), 0), float3(.36 * sin(a), .36 * cos(a), 0), .010, .010), 86) } }
    { float3 rear = float3(-.62, -.36, 0); float3 pedal = float3(-.06, -.40, 0); float3 seat = float3(-.22, .20, 0); float3 head = float3(.42, .24, 0); float3 front = float3(.62, -.36, 0);
      ADD(bar_(q, rear, pedal, .042, .042), 72) ADD(bar_(q, rear, seat, .042, .042), 72) ADD(bar_(q, pedal, seat, .048, .048), 72) ADD(bar_(q, seat, head, .048, .048), 72) ADD(bar_(q, pedal, head, .048, .048), 72) ADD(bar_(q, head, front, .045, .045), 72)
      ADD(bar_(q, seat, float3(-.25, .36, 0), .030, .030), 86) ADD(egg(q - float3(-.27, .40, 0), float3(.20, .065, .11)), 102) ADD(bar_(q, head, float3(.36, .48, 0), .032, .032), 86) ADD(bar_(q, float3(.36, .48, 0), float3(.54, .52, 0), .040, .040), 102)
      ADD(cyl(float3(q.x + .06, q.z, q.y + .40), .13, .060, .02), 13) }
""", ""),
    "chefhat": ("""
    float3 q = turny(turnx(p, .14), .22);
    ADD(cyl(q - float3(0, -.50, 0), .52, .30, .07), 71)
    ADD(egg(q - float3(0, .24, 0), float3(.58, .50, .52)), 71) for (int i = 0; i < 5; i++) { float a = 1.2566 * float(i) + .3; ADD(egg(q - float3(.50 * sin(a), .14, .44 * cos(a)), float3(.34, .34, .32)), 71) }
    ADD(ringy(q - float3(0, -.66, 0), .53, .035), 72)
    ADD(bar_(q, float3(.52, -.90, .50), float3(.92, -.30, .34), .050, .050), 18) ADD(egg(turnz(q - float3(.98, -.20, .32), -.6), float3(.13, .20, .070)), 18)
""", ""),
    "crystalball": ("""
    float3 q = turny(turnx(p, .14), .24);
    ADD(length(q - float3(0, .18, 0)) - .66, 107)
    ADD(cyl(q - float3(0, -.54, 0), .46, .085, .04), 13) ADD(bar_(q, float3(0, -.60, 0), float3(0, -.86, 0), .36, .56), 11)
    ADD(egg(q - float3(-.24, .44, .58), float3(.14, .085, .040)), 71)
    for (int i = 0; i < 3; i++) { float3 c = q - (i == 0 ? float3(.10, .06, .64) : (i == 1 ? float3(.26, .17, .60) : float3(.38, -.02, .50))); ADD(length(c) - (.050 - .008 * float(i)), 104) }
""", ""),
    "tripodcamera": ("""
    float3 q = turny(turnx(p, .10), .46);
    ADD(box(q - float3(0, .30, 0), float3(.50, .36, .30), .07), 102) ADD(box(q - float3(0, .30, 0), float3(.52, .050, .32), .02), 13)
    ADD(cyl(float3(q.x, q.z - .42, q.y - .30), .25, .14, .03), 13) ADD(egg(q - float3(0, .30, .57), float3(.19, .19, .055)), 20)
    ADD(box(q - float3(-.20, .74, 0), float3(.17, .085, .17), .03), 14) ADD(cyl(q - float3(.28, .72, 0), .07, .050, .02), 72)
    ADD(cyl(q - float3(0, -.12, 0), .17, .055, .02), 14)
    for (int i = 0; i < 3; i++) { float a = 2.0944 * float(i) + .5; ADD(bar_(q, float3(0, -.14, 0), float3(.62 * sin(a), -.96, .52 * cos(a)), .055, .040), 18) }
""", ""),
    "pinwheel": ("""
    float3 q = turny(turnx(p, .06), .20);
    ADD(bar_(q, float3(0, .22, -.08), float3(.06, -1.00, -.08), .045, .045), 18)
    for (int i = 0; i < 4; i++) { float a = 1.5708 * float(i) + .35; float3 c = turnz(q - float3(0, .22, 0), a); int k = i == 0 ? 72 : (i == 1 ? 104 : (i == 2 ? 105 : 108));
      ADD(max(max(bar_(c, float3(0, 0, 0), float3(0, .50, 0), .02, .40), abs(c.z) - .024), -c.x) * .9, k)
      ADD(max(max(bar_(c, float3(0, .02, .032), float3(0, .34, .032), .01, .17), abs(c.z - .032) - .012), -c.x) * .9, 10) }
    ADD(length(q - float3(0, .22, .09)) - .105, 13)
""", ""),
    "goldbars": ("""
    float3 q = turny(turnx(p, .30), .36);
    for (int i = 0; i < 6; i++) { float3 at = i < 3 ? float3(-.60 + .60 * float(i), -.62, 0) : (i < 5 ? float3(-.30 + .60 * float(i - 3), -.24, 0) : float3(0, .14, 0)); float3 c = q - at;
      float bar = max(box(c, float3(.27, .17, .46), .035), (abs(c.x) + c.y * .55 - .24) * .85); ADD(bar, 104) }
    ADD(box(q - float3(0, -.84, 0), float3(1.02, .045, .60), .025), 37)
""", ""),
    "cardreader": ("""
    float3 q = turny(turnx(p, .34), .30);
    ADD(box(q - float3(0, -.08, 0), float3(.54, .84, .17), .13), 14)
    ADD(box(q - float3(0, .40, .18), float3(.42, .30, .012), .008), 22) ADD(bar_(q, float3(-.16, .40, .20), float3(-.04, .29, .20), .035, .035), 71) ADD(bar_(q, float3(-.04, .29, .20), float3(.19, .52, .20), .035, .035), 71)
    for (int j = 0; j < 3; j++) { for (int i = 0; i < 3; i++) { int k = j == 2 ? (i == 0 ? 72 : (i == 1 ? 104 : 108)) : 71; ADD(box(q - float3(-.29 + .29 * float(i), -.14 - .23 * float(j), .19), float3(.105, .075, .035), .030), k) } }
    { float3 c = turnz(q - float3(.14, .90, -.04), -.14); ADD(box(c, float3(.36, .25, .030), .02), 105) ADD(box(c - float3(-.18, .03, .035), float3(.085, .065, .008), .006), 13) }
""", ""),
    "matchbox": ("""
    float3 q = turny(turnx(p, .36), .34);
    ADD(box(q - float3(-.10, -.52, 0), float3(.66, .22, .40), .03), 72) ADD(box(q - float3(-.10, -.52, .41), float3(.60, .15, .010), .005), 102) ADD(box(q - float3(-.10, -.295, 0), float3(.34, .010, .26), .005), 104)
    ADD(box(q - float3(.60, -.52, 0), float3(.16, .17, .36), .02), 18)
    ADD(bar_(q, float3(.02, -.24, .10), float3(.42, .50, .02), .045, .045), 18) ADD(egg(turnz(q - float3(.44, .55, .02), -.5), float3(.085, .11, .085)), 37)
    ADD(egg(q - float3(.47, .72, .02), float3(.16, .17, .13)), 109) ADD(bar_(q, float3(.47, .74, .02), float3(.55, 1.14, .02), .145, .006), 109)
    ADD(egg(q - float3(.47, .68, .12), float3(.085, .11, .070)), 104) ADD(bar_(q, float3(.47, .70, .13), float3(.51, .94, .13), .070, .006), 104)
""", ""),
    "marketstall": ("""
    float3 q = turny(turnx(p, .20), .30);
    ADD(box(q - float3(0, -.56, 0), float3(.80, .32, .36), .03), 18) ADD(box(q - float3(0, -.22, 0), float3(.88, .045, .44), .015), 11)
    for (int i = 0; i < 2; i++) { float x = i == 0 ? -.80 : .80; ADD(bar_(q, float3(x, -.24, .30), float3(x, .52, .30), .035, .035), 11) ADD(bar_(q, float3(x, -.24, -.34), float3(x, .66, -.34), .035, .035), 11) }
    for (int i = 0; i < 6; i++) { float x = -.75 + .30 * float(i); int k = i % 2 == 0 ? 72 : 71; float3 c = turnx(q - float3(x, .66, 0), .26); ADD(box(c, float3(.150, .045, .48), .02), k) ADD(egg(q - float3(x, .50, .47), float3(.150, .11, .035)), k) }
    for (int i = 0; i < 3; i++) { ADD(length(q - float3(-.52 + .19 * float(i), -.08, .20)) - .11, 84) ADD(length(q - float3(.18 + .19 * float(i), -.08, .14)) - .11, 109) }
    ADD(length(q - float3(-.42, .07, .18)) - .11, 84) ADD(length(q - float3(.37, .07, .12)) - .11, 109)
""", ""),
    "beachumbrella": ("""
    float3 q = turny(turnx(p, .22), .24);
    ADD(egg(q - float3(0, -.86, 0), float3(1.00, .090, .66)), 104)
    { float3 c = turnz(q - float3(-.16, .30, -.08), -.20); float dome = max(max(egg(c, float3(.82, .50, .70)), -egg(c - float3(0, -.07, 0), float3(.77, .46, .65))), -c.y); int k = fract(atan2(c.x, c.z) * 1.273) < .5 ? 72 : 71; ADD(dome * .8, k) ADD(length(c - float3(0, .52, 0)) - .065, 13) }
    ADD(bar_(q, float3(-.18, .70, -.08), float3(-.44, -.86, -.08), .032, .032), 86)
    ADD(box(turnz(q - float3(.42, -.54, .18), .16), float3(.38, .045, .22), .025), 105) ADD(box(turnz(q - float3(.84, -.30, .18), .90), float3(.24, .045, .22), .025), 105)
    ADD(length(q - float3(-.72, -.66, .34)) - .17, 108) ADD(ringy(q - float3(-.72, -.66, .34), .17, .030), 71)
""", ""),
}
