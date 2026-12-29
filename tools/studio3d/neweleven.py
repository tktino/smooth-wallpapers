"""The new look, twenty more: real things with material and light, each for one app.
A thing: (shape, look). Materials are those of the batches before; no shape writes to a part of a point."""
from newfive import STUFF

THINGS = {
    "lightbulb": ("""
    float3 q = turny(turnx(p, .10), .20);
    ADD(length(q - float3(0, .30, 0)) - .56, 85) ADD(bar_(q, float3(0, .02, 0), float3(0, -.38, 0), .34, .25), 85)
    for (int i = 0; i < 4; i++) { ADD(ringy(q - float3(0, -.42 - .11 * float(i), 0), .25, .060), 86) }
    ADD(cyl(q - float3(0, -.86, 0), .14, .060, .04), 14)
    for (int i = 0; i < 5; i++) { float a = -1.5708 + .7854 * float(i); ADD(bar_(q, float3(.74 * sin(a), .30 + .74 * cos(a), 0), float3(.98 * sin(a), .30 + .98 * cos(a), 0), .050, .050), 104) }
""", ""),
    "spinningtop": ("""
    float3 q = turnz(turnx(p, .22), .26);
    ADD(egg(q - float3(0, .06, 0), float3(.76, .34, .76)), 72) ADD(bar_(q, float3(0, -.04, 0), float3(0, -.78, 0), .50, .030), 105)
    ADD(ringy(q - float3(0, .10, 0), .74, .070), 104) ADD(ringy(q - float3(0, -.22, 0), .46, .055), 108)
    ADD(cyl(q - float3(0, .56, 0), .085, .24, .03), 18) ADD(length(q - float3(0, .84, 0)) - .140, 104)
""", ""),
    "pencilcup": ("""
    float3 q = turny(turnx(p, .22), .24);
    { float3 c = q - float3(0, -.46, 0); ADD(max(cyl(c, .52, .48, .06), -cyl(c - float3(0, .16, 0), .44, .48, .03)), 105) ADD(ringy(c - float3(0, .46, 0), .49, .045), 71) }
    for (int i = 0; i < 4; i++) { float x = -.27 + .18 * float(i); float lean = x * .55; int k = i == 0 ? 72 : (i == 1 ? 104 : (i == 2 ? 108 : 109)); float z = i % 2 == 0 ? -.08 : .12; float top = .48 + .14 * float(i % 3);
      float3 a = float3(x, -.50, z); float3 b = float3(x + lean, top, z); float3 tip = float3(x + lean * 1.20, top + .24, z);
      ADD(bar_(q, a, b, .085, .085), k) ADD(bar_(q, b, tip, .085, .016), 18) ADD(bar_(q, b + (tip - b) * .66, b + (tip - b) * 1.06, .040, .006), k) }
""", ""),
    "quill": ("""
    float3 q = turny(turnx(p, .14), .22);
    { float3 c = q - float3(-.20, -.56, .08); ADD(box(c, float3(.46, .32, .34), .20), 105) ADD(cyl(c - float3(0, .38, 0), .19, .085, .03), 13) ADD(cyl(c - float3(0, .47, 0), .13, .014, .006), 14) }
    ADD(bar_(q, float3(-.20, -.06, .08), float3(.66, .96, -.06), .032, .016), 10)
    { float3 c = turnz(q - float3(.36, .58, -.03), -.70); float leaf = max(egg(c, float3(.25, .66, .055)), -(length(c.xy - float2(.27, -.10)) - .12)); ADD(leaf, 71) ADD(bar_(c, float3(0, -.64, .055), float3(0, .60, .045), .022, .010), 109) }
""", ""),
    "lectern": ("""
    float3 q = turny(turnx(p, .14), .34);
    ADD(box(q - float3(0, -.90, 0), float3(.56, .070, .38), .03), 11) ADD(box(q - float3(0, -.34, 0), float3(.34, .52, .20), .05), 18)
    { float3 c = turnx(q - float3(0, .28, .06), .46); ADD(box(c, float3(.68, .070, .44), .03), 11) ADD(box(c - float3(0, .080, -.02), float3(.46, .014, .32), .006), 10)
      for (int j = 0; j < 4; j++) { ADD(box(c - float3(0, .098, -.22 + .13 * float(j)), float3(.34, .006, .022), .004), 14) } ADD(box(c - float3(0, .06, .42), float3(.68, .060, .040), .02), 13) }
    ADD(bar_(q, float3(.52, .36, -.20), float3(.66, .80, -.20), .024, .024), 86) ADD(egg(q - float3(.68, .88, -.18), float3(.11, .13, .11)), 14)
""", ""),
    "eggcarton": ("""
    float3 q = turny(turnx(p, .52), .28);
    ADD(box(q - float3(0, -.34, 0), float3(.96, .18, .66), .10), 30)
    for (int j = 0; j < 2; j++) { for (int i = 0; i < 3; i++) { float3 c = q - float3(-.58 + .58 * float(i), -.02, -.30 + .60 * float(j)); ADD(ringy(c - float3(0, -.13, 0), .23, .065), 30)
      if (!(i == 2 && j == 1)) { int k = (i + j) % 2 == 0 ? 71 : 110; ADD(egg(c - float3(0, .07, 0), float3(.21, .29, .21)), k) } } }
""", ""),
    "calculator": ("""
    float3 q = turny(turnx(p, .30), .24);
    ADD(box(q - float3(0, 0, 0), float3(.66, .92, .13), .09), 79)
    ADD(box(q - float3(0, .56, .14), float3(.50, .22, .020), .008), 10) for (int i = 0; i < 3; i++) { ADD(box(q - float3(.34 - .17 * float(i), .54, .165), float3(.045, .11, .008), .004), 14) }
    for (int j = 0; j < 4; j++) { for (int i = 0; i < 3; i++) { int k = (i == 2 && j == 3) ? 109 : (i == 2 ? 104 : 71); ADD(box(q - float3(-.36 + .36 * float(i), .14 - .29 * float(j), .16), float3(.125, .095, .045), .035), k) } }
""", ""),
    "marbles": ("""
    float3 q = turny(turnx(p, .58), .22);
    ADD(box(q - float3(0, -.34, 0), float3(.90, .10, .90), .09), 18)
    for (int j = 0; j < 3; j++) { for (int i = 0; i < 3; i++) { float3 c = q - float3(-.52 + .52 * float(i), -.04, -.52 + .52 * float(j)); int k = (i + 2 * j) % 3 == 0 ? 106 : ((i + 2 * j) % 3 == 1 ? 105 : 108); if (i == 1 && j == 1) k = 104; ADD(length(c) - .235, k) ADD(ringy(c - float3(0, -.20, 0), .17, .030), 11) } }
""", ""),
    "directorchair": ("""
    float3 q = turny(turnx(p, .14), .76);
    for (int i = 0; i < 2; i++) { float x = i == 0 ? -.58 : .58; ADD(bar_(q, float3(x, .02, .40), float3(x, -.94, -.40), .050, .050), 18) ADD(bar_(q, float3(x, .02, -.40), float3(x, -.94, .40), .050, .050), 18)
      ADD(bar_(q, float3(x, .04, -.34), float3(x, .92, -.40), .050, .050), 18) ADD(bar_(q, float3(x, .24, -.34), float3(x, .24, .38), .055, .055), 11) ADD(bar_(q, float3(x, .02, .34), float3(x, .24, .34), .045, .045), 18) }
    ADD(box(q - float3(0, -.04, .02), float3(.58, .050, .34), .03), 72) ADD(box(q - float3(0, .68, -.39), float3(.62, .17, .035), .015), 72)
""", ""),
    "sandcastle": ("""
    float3 q = turny(turnx(p, .24), .30);
    ADD(cyl(q - float3(0, -.84, 0), 1.00, .070, .05), 104)
    ADD(box(q - float3(0, -.48, 0), float3(.56, .30, .34), .04), 23)
    for (int i = 0; i < 2; i++) { float x = i == 0 ? -.60 : .60; ADD(cyl(q - float3(x, -.28, .06), .27, .50, .04), 23) for (int j = 0; j < 6; j++) { float a = 1.0472 * float(j); ADD(box(q - float3(x + .21 * sin(a), .28, .06 + .21 * cos(a)), float3(.062, .075, .062), .015), 23) } }
    ADD(cyl(q - float3(0, -.02, -.06), .25, .30, .04), 23) ADD(bar_(q, float3(0, .26, -.06), float3(0, .62, -.06), .28, .020), 72)
    ADD(bar_(q, float3(0, .60, -.06), float3(0, .98, -.06), .022, .022), 11) ADD(box(q - float3(.17, .87, -.06), float3(.16, .095, .018), .008), 105)
    ADD(box(q - float3(0, -.62, .35), float3(.13, .17, .020), .010), 11)
""", ""),
    "compass": ("""
    float3 q = turny(turnx(p, -.16), .24);
    ADD(cyl(float3(q.x, q.z, q.y), .82, .16, .07), 13) ADD(cyl(float3(q.x, q.z - .15, q.y), .66, .030, .012), 10) ADD(hoop(q - float3(0, 0, .17), .72, .060), 13)
    for (int i = 0; i < 8; i++) { float a = .7854 * float(i); float len_ = i % 2 == 0 ? .14 : .07; ADD(bar_(q, float3((.58 - len_) * sin(a), (.58 - len_) * cos(a), .19), float3(.58 * sin(a), .58 * cos(a), .19), .022, .022), 14) }
    ADD(bar_(q, float3(0, 0, .22), float3(.25, .40, .22), .11, .010), 72) ADD(bar_(q, float3(0, 0, .22), float3(-.25, -.40, .22), .11, .010), 105) ADD(length(q - float3(0, 0, .27)) - .085, 86)
    ADD(hoop(q - float3(0, .98, 0), .15, .050), 13)
""", ""),
    "parkbench": ("""
    float3 q = turny(turnx(p, .22), .36);
    for (int i = 0; i < 3; i++) { ADD(box(q - float3(0, -.20, -.18 + .22 * float(i)), float3(.94, .045, .090), .025), 18) }
    for (int i = 0; i < 2; i++) { ADD(box(q - float3(0, .14 + .30 * float(i), -.30 - .04 * float(i)), float3(.94, .11, .040), .025), 18) }
    for (int i = 0; i < 2; i++) { float x = i == 0 ? -.76 : .76; ADD(bar_(q, float3(x, -.26, .28), float3(x, -.82, .34), .060, .060), 14) ADD(bar_(q, float3(x, -.26, -.38), float3(x, -.82, -.50), .060, .060), 14) ADD(bar_(q, float3(x, -.26, -.40), float3(x, .52, -.52), .060, .060), 14)
      ADD(bar_(q, float3(x, .08, -.44), float3(x, .08, .26), .055, .055), 14) ADD(bar_(q, float3(x, .08, .26), float3(x, -.24, .26), .055, .055), 14) }
    ADD(egg(q - float3(0, -.86, 0), float3(1.00, .060, .56)), 82)
""", ""),
    "parachute": ("""
    float3 q = turny(turnx(p, .12), .30);
    { float3 c = q - float3(0, .24, 0); float dome = max(max(egg(c, float3(.94, .72, .66)), -egg(c - float3(0, -.10, 0), float3(.86, .66, .60))), .02 - c.y); int k = fract(atan2(c.x, c.z) * .955) < .5 ? 109 : 71; ADD(dome * .8, k) }
    for (int i = 0; i < 4; i++) { float x = i < 2 ? -.82 : .82; float z = i % 2 == 0 ? -.24 : .24; ADD(bar_(q, float3(x, .28, z), float3(x * .25, -.50, z * .6), .014, .014), 10) }
    ADD(box(q - float3(0, -.72, 0), float3(.30, .24, .26), .04), 18) ADD(box(q - float3(0, -.72, 0), float3(.315, .045, .275), .015), 11) ADD(box(q - float3(0, -.72, 0), float3(.045, .255, .275), .015), 11)
""", ""),
    "bed": ("""
    float3 q = turny(turnx(p, .34), .50);
    ADD(box(q - float3(-.86, -.14, 0), float3(.080, .62, .60), .06), 11) ADD(box(q - float3(.86, -.40, 0), float3(.075, .34, .60), .05), 11)
    ADD(box(q - float3(0, -.46, 0), float3(.84, .17, .55), .08), 71)
    ADD(box(q - float3(.24, -.30, 0), float3(.62, .14, .58), .10), 105) ADD(box(q - float3(-.30, -.18, 0), float3(.085, .045, .59), .030), 71)
    ADD(box(q - float3(-.57, -.18, 0), float3(.19, .095, .47), .09), 10)
    for (int i = 0; i < 4; i++) { float3 c = float3(i < 2 ? -.86 : .86, -.84, i % 2 == 0 ? -.50 : .50); ADD(length(q - c) - .085, 11) }
""", ""),
    "microphone": ("""
    float3 q = turny(turnx(p, .08), .26);
    { float3 c = q - float3(0, .38, 0); ADD(egg(c, float3(.42, .56, .34)), 86) for (int i = 0; i < 5; i++) { float y = -.30 + .15 * float(i); ADD(ringy(c - float3(0, y, 0), .40 * sqrt(max(0.0, 1.0 - y * y / .31)), .024), 14) } }
    { float3 c = q - float3(0, .22, 0); ADD(max(both(abs(length(c.xy) - .56) - .055, abs(c.z) - .065, .03), c.y) * .9, 72) }
    ADD(bar_(q, float3(0, -.34, 0), float3(0, -.78, 0), .075, .075), 72) ADD(cyl(q - float3(0, -.86, 0), .46, .075, .04), 72)
    for (int i = 0; i < 2; i++) { float u = i == 0 ? -1.0 : 1.0; ADD(bar_(q, float3(.36 * u, .21, 0), float3(.56 * u, .21, 0), .048, .048), 116) }
""", ""),
    "goal": ("""
    float3 q = turny(turnx(p, .16), .30);
    for (int i = 0; i < 2; i++) { float x = i == 0 ? -.92 : .92; ADD(bar_(q, float3(x, -.72, .10), float3(x, .66, .10), .060, .060), 71) ADD(bar_(q, float3(x, .66, .10), float3(x, -.72, -.54), .030, .030), 71) }
    ADD(bar_(q, float3(-.92, .66, .10), float3(.92, .66, .10), .060, .060), 71)
    for (int i = 0; i < 7; i++) { float x = -.69 + .23 * float(i); ADD(bar_(q, float3(x, .66, .08), float3(x, -.72, -.54), .010, .010), 10) }
    for (int j = 1; j < 5; j++) { float t = .2 * float(j); ADD(bar_(q, float3(-.92, .66 - 1.38 * t, .10 - .64 * t), float3(.92, .66 - 1.38 * t, .10 - .64 * t), .010, .010), 10) }
    ADD(egg(q - float3(0, -.82, 0), float3(1.08, .070, .70)), 82)
    { float3 c = q - float3(.22, -.40, .52); ADD(length(c) - .34, 71) ADD(max(length(c - float3(0, 0, .34)) - .12, length(c) - .343), 14) for (int i = 0; i < 5; i++) { float a = 1.2566 * float(i); ADD(max(length(c - float3(.30 * sin(a), .30 * cos(a), .16)) - .090, length(c) - .343), 14) } }
""", ""),
    "foldedshirts": ("""
    float3 q = turny(turnx(p, .46), .30);
    for (int i = 0; i < 3; i++) { float3 c = q - float3(.05 * float(i % 2), -.52 + .30 * float(i), 0); int k = i == 0 ? 105 : (i == 1 ? 104 : 79); ADD(box(c, float3(.76, .12, .58), .09), k)
      if (i == 2) { ADD(bar_(c, float3(-.24, .13, -.52), float3(0, .14, -.22), .075, .055), 71) ADD(bar_(c, float3(.24, .13, -.52), float3(0, .14, -.22), .075, .055), 71) for (int j = 0; j < 3; j++) { ADD(length(c - float3(0, .13, -.06 + .22 * float(j))) - .045, 71) } } }
""", ""),
    "boxcamera": ("""
    float3 q = turny(turnx(p, .16), .32);
    ADD(box(q - float3(0, -.12, 0), float3(.80, .60, .32), .12), 103) ADD(box(q - float3(0, -.12, 0), float3(.82, .16, .34), .03), 71)
    ADD(cyl(float3(q.x, q.z - .40, q.y + .12), .40, .10, .03), 86) ADD(cyl(float3(q.x, q.z - .50, q.y + .12), .29, .045, .02), 14) ADD(egg(q - float3(0, -.12, .54), float3(.20, .20, .07)), 20) ADD(length(q - float3(-.08, -.04, .62)) - .035, 71)
    ADD(box(q - float3(-.42, .56, 0), float3(.20, .10, .18), .04), 86) ADD(cyl(q - float3(.46, .52, 0), .11, .060, .02), 72) ADD(box(q - float3(.54, .24, .33), float3(.13, .09, .020), .01), 85)
""", ""),
    "turntable": ("""
    float3 q = turny(turnx(p, .66), .24);
    ADD(box(q - float3(0, -.34, 0), float3(.98, .18, .78), .08), 18)
    ADD(cyl(q - float3(-.20, -.12, 0), .66, .045, .015), 14) for (int i = 0; i < 2; i++) { ADD(ringy(q - float3(-.20, -.07, 0), .38 + .15 * float(i), .010), 86) }
    ADD(cyl(q - float3(-.20, -.055, 0), .23, .022, .008), 72) ADD(cyl(q - float3(-.20, -.01, 0), .040, .060, .015), 86)
    ADD(cyl(q - float3(.70, -.07, -.48), .16, .09, .03), 86) ADD(bar_(q, float3(.70, .05, -.48), float3(.72, .05, .06), .040, .040), 86) ADD(bar_(q, float3(.72, .05, .06), float3(.30, .02, .34), .040, .040), 86) ADD(box(turny(q - float3(.28, .01, .36), -.9), float3(.07, .045, .11), .02), 72)
    ADD(cyl(q - float3(.72, -.11, .54), .10, .040, .015), 104)
""", ""),
    "blockpuzzle": ("""
    float3 q = turny(turnx(p, .62), .26);
    ADD(box(q - float3(0, -.34, 0), float3(.92, .10, .92), .06), 11)
    for (int j = 0; j < 4; j++) { for (int i = 0; i < 4; i++) { int k = 0;
      if ((j == 0 && i < 2) || (j == 1 && i == 0)) k = 109; if ((j == 0 && i >= 2) || (i == 3 && j >= 1)) k = 79; if ((i == 0 && j >= 2) || (i == 1 && j == 3)) k = 103; if ((j == 1 && (i == 1 || i == 2)) || (j == 2 && i == 1)) k = 76;
      if (k != 0) { ADD(box(q - float3(-.60 + .40 * float(i), -.13, -.60 + .40 * float(j)), float3(.185, .13, .185), .045), k) } } }
""", ""),
}
