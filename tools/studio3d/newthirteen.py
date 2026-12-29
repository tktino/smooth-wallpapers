"""The new look, twenty more: real things with material and light, each for one app.
A thing: (shape, look). Materials are those of the batches before; no shape writes to a part of a point."""
from newfive import STUFF

THINGS = {
    "speakerbox": ("""
    float3 q = turny(turnx(p, .16), .34);
    ADD(box(q - float3(0, -.08, 0), float3(.56, .80, .36), .09), 107)
    ADD(hoop(q - float3(0, -.30, .37), .33, .050), 86) ADD(egg(q - float3(0, -.30, .36), float3(.29, .29, .070)), 14) ADD(length(q - float3(0, -.30, .41)) - .085, 86)
    ADD(hoop(q - float3(0, .36, .37), .15, .038), 86) ADD(egg(q - float3(0, .36, .36), float3(.12, .12, .045)), 14)
    ADD(bar_(q, float3(-.30, .74, 0), float3(-.30, .92, 0), .045, .045), 86) ADD(bar_(q, float3(.30, .74, 0), float3(.30, .92, 0), .045, .045), 86) ADD(bar_(q, float3(-.30, .94, 0), float3(.30, .94, 0), .065, .065), 14)
    for (int i = 0; i < 2; i++) { float3 c = q - float3(.72 + .16 * float(i), .28 + .34 * float(i), .20); ADD(egg(turnz(c, .4), float3(.11, .085, .050)), 104) ADD(bar_(c, float3(.09, .01, 0), float3(.09, .34, 0), .028, .028), 104) }
""", ""),
    "thermalbag": ("""
    float3 q = turny(turnx(p, .18), .38);
    ADD(box(q - float3(0, -.22, 0), float3(.72, .60, .50), .10), 108)
    ADD(box(q - float3(0, .40, 0), float3(.76, .11, .54), .07), 108) ADD(box(q - float3(0, .27, .02), float3(.765, .022, .545), .01), 14)
    ADD(max(hoop(q - float3(0, .46, 0), .34, .055), .48 - q.y), 14)
    ADD(box(q - float3(0, -.32, .51), float3(.30, .24, .018), .02), 71)
    ADD(cyl(float3(q.x, q.z - .54, q.y + .32), .15, .020, .008), 109) ADD(bar_(q, float3(.02, -.20, .56), float3(.12, -.08, .56), .030, .030), 108)
""", ""),
    "walkietalkie": ("""
    float3 q = turnz(turny(turnx(p, .12), .34), -.14);
    ADD(box(q - float3(0, -.16, 0), float3(.42, .74, .20), .12), 104)
    ADD(bar_(q, float3(-.24, .56, 0), float3(-.24, 1.08, 0), .085, .060), 14) ADD(cyl(q - float3(.18, .66, 0), .11, .085, .03), 14)
    ADD(box(q - float3(0, .26, .21), float3(.27, .17, .014), .01), 22)
    for (int j = 0; j < 4; j++) { ADD(box(q - float3(0, -.14 - .14 * float(j), .205), float3(.27, .035, .016), .012), 14) }
    ADD(box(q - float3(-.45, .12, 0), float3(.045, .22, .12), .03), 72) ADD(length(q - float3(.0, -.76, .21)) - .075, 72)
""", ""),
    "pictureframe": ("""
    float3 q = turny(turnx(p, .12), .26);
    ADD(box(q - float3(0, -.02, 0), float3(.86, .72, .075), .035), 13) ADD(box(q - float3(0, -.02, .055), float3(.68, .54, .030), .008), 105)
    ADD(egg(q - float3(.28, .24, .09), float3(.15, .15, .030)), 104)
    { float3 c = q - float3(0, -.02, .09); ADD(max(max((abs(c.x + .22) * .9 + c.y - .10) * .7, max(-c.y - .54, abs(c.x) - .66)), abs(c.z) - .018), 79) ADD(max(max((abs(c.x - .26) * .9 + c.y + .10) * .7, max(-c.y - .54, abs(c.x) - .66)), abs(c.z - .01) - .018), 108) }
    for (int i = 0; i < 2; i++) { float3 c = q - float3(.80 + .10 * float(i), .70 - .34 * float(i), .14); float s = .17 - .06 * float(i); ADD(bar_(c, float3(0, -s, 0), float3(0, s, 0), .022, .022), 71) ADD(bar_(c, float3(-s, 0, 0), float3(s, 0, 0), .022, .022), 71) }
    ADD(bar_(q, float3(.20, -.30, -.08), float3(.30, -.86, -.50), .055, .055), 11)
""", ""),
    "guitar": ("""
    float3 q = turnz(turny(p, .22), -.66);
    ADD(max(egg(q - float3(0, -.56, 0), float3(.52, .46, .30)), abs(q.z) - .14), 109)
    ADD(max(egg(q - float3(0, -.08, 0), float3(.38, .34, .30)), abs(q.z) - .138), 109)
    ADD(cyl(float3(q.x, q.z - .145, q.y + .26), .17, .014, .006), 14) ADD(hoop(q - float3(0, -.26, .155), .19, .018), 18)
    ADD(box(q - float3(0, -.72, .16), float3(.19, .040, .022), .012), 11)
    ADD(box(q - float3(0, .52, .09), float3(.085, .56, .040), .015), 11) ADD(box(q - float3(0, 1.20, .09), float3(.13, .17, .045), .035), 109)
    for (int i = 0; i < 3; i++) { float y = 1.12 + .10 * float(i); ADD(length(q - float3(-.17, y, .09)) - .040, 86) ADD(length(q - float3(.17, y, .09)) - .040, 86) }
    for (int i = 0; i < 3; i++) { float x = -.045 + .045 * float(i); ADD(bar_(q, float3(x, -.72, .19), float3(x, 1.08, .145), .007, .007), 86) }
""", ""),
    "cassette": ("""
    float3 q = turny(turnx(p, .16), .30);
    ADD(box(q, float3(.96, .62, .13), .07), 79)
    ADD(box(q - float3(0, .12, .135), float3(.80, .38, .014), .010), 71) ADD(box(q - float3(0, .38, .15), float3(.80, .085, .006), .004), 109)
    ADD(box(q - float3(0, .06, .15), float3(.50, .17, .012), .08), 14)
    for (int i = 0; i < 2; i++) { float x = i == 0 ? -.30 : .30; float3 c = q - float3(x, .06, .17); ADD(hoop(c, .11, .035), 71) for (int j = 0; j < 3; j++) { float a = 2.0944 * float(j); ADD(bar_(c, float3(0, 0, 0), float3(.085 * sin(a), .085 * cos(a), 0), .020, .020), 71) } }
    ADD(box(q - float3(0, -.44, .14), float3(.50, .13, .022), .012), 86) for (int i = 0; i < 4; i++) { ADD(length(q - float3(-.33 + .22 * float(i), -.44, .17)) - .038, 14) }
""", ""),
    "toypiano": ("""
    float3 q = turny(turnx(p, .42), .28);
    ADD(box(q - float3(0, -.20, -.16), float3(.80, .24, .42), .09), 72) ADD(box(q - float3(0, .08, -.34), float3(.82, .060, .26), .03), 72)
    ADD(box(q - float3(0, -.20, .36), float3(.78, .045, .16), .012), 71)
    for (int i = 0; i < 8; i++) { ADD(box(q - float3(-.58 + .19 * float(i), -.152, .36), float3(.004, .004, .16), .002), 14) }
    for (int i = 0; i < 6; i++) { int k = i; float x = -.585 + .19 * float(k) + (k >= 2 ? .19 : 0.0) + (k >= 5 ? .19 : 0.0); ADD(box(q - float3(x, -.11, .28), float3(.052, .048, .085), .012), 14) }
    for (int i = 0; i < 2; i++) { float x = i == 0 ? -.66 : .66; ADD(bar_(q, float3(x, -.42, .10), float3(x, -.92, .14), .070, .050), 11) } ADD(bar_(q, float3(0, -.42, -.40), float3(0, -.92, -.48), .070, .050), 11)
    ADD(box(turnx(q - float3(0, .40, -.36), -.30), float3(.44, .25, .022), .012), 10)
""", ""),
    "shoppingbags": ("""
    float3 q = turny(turnx(p, .14), .30);
    ADD(box(q - float3(-.32, -.14, -.16), float3(.42, .60, .24), .04), 105) ADD(max(hoop(q - float3(-.32, .46, -.16), .22, .030), .46 - q.y), 71)
    ADD(box(q - float3(.34, -.38, .24), float3(.40, .40, .22), .04), 104) ADD(max(hoop(q - float3(.34, .02, .24), .19, .030), .02 - q.y), 72)
    ADD(box(turnz(q - float3(-.42, .54, -.16), .30), float3(.16, .22, .05), .03), 71)
    ADD(box(turnz(q - float3(.28, .08, .22), -.26), float3(.14, .16, .05), .05), 79)
""", ""),
    "globe": ("""
    float3 q = turny(turnx(p, .10), .18);
    { float3 c = q - float3(0, .20, 0); ADD(length(c) - .62, 105)
      for (int i = 0; i < 6; i++) { float3 d = i == 0 ? float3(-.28, .30, .46) : (i == 1 ? float3(-.10, .04, .58) : (i == 2 ? float3(.02, -.30, .50) : (i == 3 ? float3(.38, .24, .40) : (i == 4 ? float3(.46, -.06, .36) : float3(-.46, -.12, .36))))); ADD(max(length(c - d) - (.24 - .025 * float(i % 3)), length(c) - .632), 108) } }
    { float3 c = turnz(q - float3(0, .20, 0), -.40); ADD(max(both(abs(length(c.xy) - .74) - .035, abs(c.z) - .035, .015), c.x) * .9, 13) ADD(length(c - float3(0, .74, 0)) - .060, 13) }
    ADD(bar_(q, float3(-.29, -.48, 0), float3(0, -.74, 0), .050, .050), 13) ADD(cyl(q - float3(0, -.86, 0), .42, .075, .04), 11)
""", ""),
    "drumkit": ("""
    float3 q = turny(turnx(p, .30), .24);
    { float3 c = q - float3(0, -.18, 0); ADD(cyl(c, .66, .34, .05), 72) ADD(cyl(c - float3(0, .35, 0), .60, .025, .010), 10) ADD(ringy(c - float3(0, .34, 0), .65, .045), 86) ADD(ringy(c - float3(0, -.33, 0), .65, .045), 86)
      for (int i = 0; i < 8; i++) { float a = .7854 * float(i) + .2; ADD(bar_(c, float3(.68 * sin(a), -.28, .68 * cos(a)), float3(.68 * sin(a), .28, .68 * cos(a)), .030, .030), 86) } }
    ADD(bar_(q, float3(-.70, .42, .30), float3(.18, .30, .10), .040, .055), 18) ADD(bar_(q, float3(.72, .50, .22), float3(-.14, .30, -.14), .040, .055), 18)
    for (int i = 0; i < 2; i++) { float x = i == 0 ? -.42 : .42; ADD(bar_(q, float3(x, -.50, .30), float3(x * 1.4, -.94, .46), .045, .045), 86) } ADD(bar_(q, float3(0, -.50, -.50), float3(0, -.94, -.74), .045, .045), 86)
""", ""),
    "cottage": ("""
    float3 q = turny(turnx(p, .20), .46);
    ADD(box(q - float3(0, -.36, 0), float3(.62, .42, .46), .04), 10)
    for (int i = 0; i < 2; i++) { float s = i == 0 ? -1.0 : 1.0; float3 c = turnz(q - float3(.36 * s, .30, 0), -.66 * s); ADD(box(c, float3(.50, .065, .56), .03), 72) }
    ADD(max(max(abs(q.x) * .78 + q.y * .99 - .46, -q.y + .04), abs(q.z) - .44) * .9, 10)
    ADD(box(q - float3(.38, .50, -.14), float3(.085, .22, .085), .02), 17)
    ADD(box(q - float3(-.20, -.52, .47), float3(.14, .24, .018), .03), 11) ADD(length(q - float3(-.12, -.52, .50)) - .028, 13)
    ADD(box(q - float3(.27, -.30, .47), float3(.17, .15, .016), .02), 85) ADD(box(q - float3(.27, -.30, .49), float3(.010, .15, .010), .004), 11) ADD(box(q - float3(.27, -.30, .49), float3(.17, .010, .010), .004), 11)
    ADD(cyl(q - float3(0, -.84, .08), .96, .055, .03), 82)
""", ""),
    "paperplane": ("""
    float3 q = turnz(turny(turnx(p, .62), .46), .24);
    for (int i = 0; i < 2; i++) { float s = i == 0 ? -1.0 : 1.0; float3 c = turnz(q, .20 * s); float wing = max(max(abs(c.y) - .022, s * -c.z), (s * c.z - (.78 - c.x) * .46) * .9); wing = max(wing, max(c.x - .86, -c.x - .72)); ADD(wing, 71) }
    ADD(max(max(abs(q.z) - .024, q.y), max((-q.y - (.86 - q.x) * .24) * .9, max(q.x - .86, -q.x - .68))), 105)
    for (int i = 0; i < 3; i++) { ADD(bar_(q, float3(-.92 - .16 * float(i), -.10 - .09 * float(i), 0), float3(-1.02 - .16 * float(i), -.13 - .09 * float(i), 0), .030 - .006 * float(i), .030 - .006 * float(i)), 104) }
""", ""),
    "binoculars": ("""
    float3 q = turny(turnx(p, .30), .40);
    for (int i = 0; i < 2; i++) { float x = i == 0 ? -.40 : .40; float3 c = q - float3(x, 0, 0); ADD(cyl(float3(c.x, c.z - .22, c.y), .36, .34, .06), 79) ADD(cyl(float3(c.x, c.z + .34, c.y), .23, .26, .05), 79) ADD(hoop(c - float3(0, 0, .57), .28, .060), 14) ADD(egg(c - float3(0, 0, .55), float3(.25, .25, .060)), 20) ADD(hoop(c - float3(0, 0, -.60), .17, .060), 14) }
    ADD(box(q - float3(0, .06, .10), float3(.14, .085, .22), .04), 14) ADD(cyl(float3(q.y - .24, q.x, q.z + .06), .095, .14, .025), 13)
""", ""),
    "stopwatch": ("""
    float3 q = turny(turnx(p, .08), .24);
    ADD(cyl(float3(q.x, q.z, q.y + .10), .76, .17, .08), 72) ADD(cyl(float3(q.x, q.z - .17, q.y + .10), .62, .025, .010), 10) ADD(hoop(q - float3(0, -.10, .19), .66, .050), 86)
    for (int i = 0; i < 12; i++) { float a = .5236 * float(i); ADD(bar_(q, float3(.46 * sin(a), -.10 + .46 * cos(a), .21), float3(.55 * sin(a), -.10 + .55 * cos(a), .21), .018, .018), 14) }
    ADD(bar_(q, float3(0, -.10, .23), float3(.28, .24, .23), .045, .018), 72) ADD(length(q - float3(0, -.10, .24)) - .070, 14)
    ADD(cyl(q - float3(0, .76, 0), .085, .085, .02), 86) ADD(cyl(q - float3(0, .90, 0), .17, .055, .025), 86)
    ADD(bar_(q, float3(.52, .48, 0), float3(.66, .62, 0), .075, .095), 86)
""", ""),
    "jeep": ("""
    float3 q = turny(turnx(p, .18), .56);
    ADD(box(q - float3(0, -.26, 0), float3(.92, .22, .46), .08), 108)
    ADD(box(q - float3(-.26, .14, 0), float3(.48, .22, .43), .08), 108) ADD(box(q - float3(-.26, .17, .44), float3(.36, .13, .012), .02), 20) ADD(box(q - float3(.23, .17, 0), float3(.014, .13, .33), .02), 20)
    ADD(box(q - float3(-.26, .38, 0), float3(.52, .040, .47), .02), 11)
    for (int i = 0; i < 2; i++) { float x = i == 0 ? -.56 : .56; for (int j = 0; j < 2; j++) { float z = j == 0 ? -.46 : .46; float3 c = q - float3(x, -.52, z); ADD(cyl(float3(c.x, c.z, c.y), .27, .11, .06), 113) ADD(cyl(float3(c.x, c.z, c.y), .12, .125, .02), 86) } }
    for (int j = 0; j < 2; j++) { ADD(length(q - float3(.93, -.18, j == 0 ? -.27 : .27)) - .095, 85) }
    ADD(box(q - float3(.93, -.34, 0), float3(.030, .085, .17), .01), 14)
""", ""),
    "filmstrip": ("""
    float3 q = turnz(turny(turnx(p, .14), .24), .20);
    { float wave = .14 * sin(q.x * 2.6); float3 c = float3(q.x, q.y, q.z - wave); ADD(box(c, float3(1.06, .50, .030), .012) * .8, 14)
      for (int i = 0; i < 3; i++) { float x = -.70 + .70 * float(i); int k = i == 0 ? 109 : (i == 1 ? 105 : 108); ADD(box(c - float3(x, 0, .036), float3(.29, .29, .010), .02) * .8, k) ADD((length(c - float3(x + .09, .09, .05)) - .075) * .8, 104) }
      for (int i = 0; i < 11; i++) { float x = -.95 + .19 * float(i); ADD(box(c - float3(x, .41, .036), float3(.045, .040, .008), .008) * .8, 10) ADD(box(c - float3(x, -.41, .036), float3(.045, .040, .008), .008) * .8, 10) } }
""", ""),
    "dumbbell": ("""
    float3 q = turnz(turny(turnx(p, .16), .46), .34);
    ADD(bar_(q, float3(-.66, 0, 0), float3(.66, 0, 0), .11, .11), 86)
    for (int i = 0; i < 2; i++) { float s = i == 0 ? -1.0 : 1.0; float3 c = q - float3(.62 * s, 0, 0); ADD(cyl(float3(c.y, c.x, c.z), .52, .13, .07), 105) float3 d = q - float3(.90 * s, 0, 0); ADD(cyl(float3(d.y, d.x, d.z), .37, .11, .06), 105) ADD(length(q - float3(1.02 * s, 0, 0)) - .095, 86) }
    for (int i = 0; i < 5; i++) { ADD(ringy(turnz(q - float3(-.20 + .10 * float(i), 0, 0), 1.5708), .112, .020), 14) }
""", ""),
    "tunnel": ("""
    float3 q = turny(turnx(p, .22), .34);
    { float3 c = q - float3(0, -.34, 0); float arch = max(max(length(c.xy) - .96, abs(c.z) - .46), -c.y - .36); float hole = min(length(c.xy) - .52, max(abs(c.x) - .52, c.y)); ADD(max(arch, -hole), 117) }
    for (int i = 0; i < 9; i++) { float a = -1.5708 + .3927 * float(i); ADD(box(turnz(q - float3(.60 * sin(a), -.34 + .60 * cos(a), .46), a), float3(.105, .085, .045), .02), 17) }
    ADD(egg(q - float3(0, .56, -.10), float3(.74, .24, .40)), 82)
    ADD(box(q - float3(0, -.72, .12), float3(1.02, .040, .62), .02), 14) for (int i = 0; i < 3; i++) { ADD(box(q - float3(0, -.675, .12 + .24 * float(i)), float3(.040, .010, .080), .005), 104) }
    ADD(length(q - float3(0, -.30, -.30)) - .14, 85)
""", ""),
    "woodtelevision": ("""
    float3 q = turny(turnx(p, .16), .32);
    ADD(box(q - float3(0, -.02, 0), float3(.94, .66, .38), .12), 11)
    ADD(box(q - float3(-.20, 0, .38), float3(.62, .50, .030), .10), 14) ADD(box(q - float3(-.20, 0, .41), float3(.54, .42, .016), .08), 79)
    ADD(bar_(q, float3(-.56, .14, .44), float3(-.34, .30, .44), .030, .030), 71)
    ADD(bar_(q, float3(-.32, -.14, .44), float3(-.32, .14, .44), .020, .020), 104) ADD(bar_(q, float3(-.32, .14, .44), float3(-.06, 0, .44), .020, .020), 104) ADD(bar_(q, float3(-.06, 0, .44), float3(-.32, -.14, .44), .020, .020), 104)
    for (int i = 0; i < 2; i++) { float3 c = q - float3(.68, .28 - .32 * float(i), .39); ADD(cyl(float3(c.x, c.z, c.y), .11, .055, .02), 13) }
    for (int i = 0; i < 3; i++) { ADD(box(q - float3(.68, -.30 - .09 * float(i), .39), float3(.14, .018, .012), .006), 14) }
    for (int i = 0; i < 2; i++) { float x = i == 0 ? -.62 : .62; ADD(bar_(q, float3(x, -.66, 0), float3(x * 1.2, -.96, 0), .080, .045), 18) }
""", ""),
    "photobox": ("""
    float3 q = turny(turnx(p, .34), .40);
    ADD(box(q - float3(0, -.52, 0), float3(.76, .32, .46), .04), 114)
    ADD(box(q - float3(0, -.52, .47), float3(.24, .11, .014), .01), 10)
    for (int i = 0; i < 4; i++) { float z = -.30 + .20 * float(i); float x = i % 2 == 0 ? -.10 : .12; float3 c = turnz(q - float3(x, -.04 - .03 * float(i), z), (i % 2 == 0 ? .10 : -.12)); ADD(box(c, float3(.48, .40, .016), .008), 10) int k = i == 3 ? 105 : (i == 2 ? 109 : 108); ADD(box(c - float3(0, .05, .018), float3(.41, .28, .008), .004), k) if (i == 3) { ADD(egg(c - float3(.18, .18, .032), float3(.09, .09, .016)), 104) ADD(max(max((abs(c.x + .10) + c.y - .08) * .7, -c.y - .22), abs(c.z - .034) - .010), 108) } }
""", ""),
}
