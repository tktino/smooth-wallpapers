"""The new look, twenty more: real things with material and light, each for one app.
A thing: (shape, look). Materials are those of the batches before; no shape writes to a part of a point."""
from newfive import STUFF

THINGS = {
    "moneyplant": ("""
    float3 q = turny(turnx(p, .18), .28);
    ADD(max(bar_(q, float3(0, -.86, 0), float3(0, -.42, 0), .36, .48), q.y + .40), 17) ADD(ringy(q - float3(0, -.39, 0), .48, .065), 17)
    ADD(cyl(q - float3(0, -.42, 0), .44, .030, .01), 93)
    ADD(bar_(q, float3(0, -.42, 0), float3(.02, .62, 0), .050, .030), 108)
    for (int i = 0; i < 5; i++) { float s = i % 2 == 0 ? -1.0 : 1.0; float y = -.16 + .19 * float(i); ADD(egg(turnz(q - float3(.30 * s, y, .02), -.55 * s), float3(.27, .13, .075)), 82) }
    ADD(egg(q - float3(.02, .72, 0), float3(.12, .20, .08)), 82)
    for (int i = 0; i < 3; i++) { float3 c = q - float3(.50 + .10 * float(i % 2), -.82 + .11 * float(i), .48); ADD(cyl(c, .24, .042, .015), 13) }
""", ""),
    "coinpurse": ("""
    float3 q = turny(turnx(p, .16), .26);
    ADD(egg(q - float3(0, -.30, 0), float3(.82, .58, .40)), 107)
    for (int i = 0; i < 5; i++) { float u = -.48 + .24 * float(i); ADD(bar_(q, float3(u * .55, .14, .24), float3(u * 1.15, -.20, .38), .014, .022), 19) }
    ADD(bar_(q, float3(-.62, .22, 0), float3(.62, .22, 0), .065, .065), 13)
    for (int i = 0; i < 2; i++) { float x = i == 0 ? -.09 : .09; ADD(length(q - float3(x, .38, 0)) - .105, 13) }
    for (int i = 0; i < 3; i++) { float3 c = q - float3(-.36 + .34 * float(i), .36 + .12 * float(i == 1), -.12); ADD(cyl(float3(c.x, c.z, c.y), .20, .040, .015), 13) }
    { float3 c = q - float3(.66, -.72, .42); ADD(cyl(float3(c.x, c.z, c.y), .23, .045, .018), 13) ADD(hoop(c - float3(0, 0, .05), .14, .018), 111) }
""", ""),
    "ballotbox": ("""
    float3 q = turny(turnx(p, .30), .34);
    ADD(box(q - float3(0, -.36, 0), float3(.72, .54, .48), .06), 71)
    ADD(box(q - float3(0, .22, 0), float3(.80, .070, .55), .03), 105)
    ADD(box(q - float3(0, .30, 0), float3(.40, .012, .055), .006), 14)
    ADD(box(turnz(q - float3(.04, .62, 0), .14), float3(.33, .36, .016), .006), 10)
    { float3 c = turnz(q - float3(.04, .62, 0), .14) - float3(-.02, -.07, .030); ADD(bar_(c, float3(0, 0, 0), float3(-.12, .12, 0), .032, .032), 108) ADD(bar_(c, float3(0, 0, 0), float3(.19, .22, 0), .032, .032), 108) }
    ADD(box(q - float3(0, -.40, .49), float3(.20, .14, .022), .008), 13)
""", ""),
    "locomotive": ("""
    float3 q = turny(turnx(p, .14), .48);
    { float3 c = q - float3(-.14, -.04, 0); ADD(cyl(float3(c.y, c.x, c.z), .36, .56, .06), 79) }
    for (int i = 0; i < 3; i++) { float3 c = q - float3(-.60 + .42 * float(i), -.04, 0); ADD(hoop(float3(c.z, c.y, c.x), .365, .028), 13) }
    ADD(box(q - float3(.64, .10, 0), float3(.30, .50, .40), .05), 72) ADD(box(q - float3(.64, .66, 0), float3(.40, .060, .48), .03), 14) ADD(box(q - float3(.64, .22, .41), float3(.16, .17, .014), .008), 85)
    ADD(bar_(q, float3(-.52, .28, 0), float3(-.52, .66, 0), .10, .15), 14) ADD(ringy(q - float3(-.52, .67, 0), .15, .035), 13) ADD(egg(q - float3(-.08, .33, 0), float3(.15, .14, .15)), 13)
    ADD(box(q - float3(.08, -.46, 0), float3(.88, .070, .34), .02), 14)
    for (int i = 0; i < 3; i++) { float r = i == 2 ? .28 : .21; float3 c = q - float3(-.52 + .50 * float(i) + .08 * float(i == 2), -.56 - .07 + r - .21, .38); ADD(cyl(float3(c.x, c.z, c.y), r, .055, .02), 14) ADD(hoop(c - float3(0, 0, .06), r * .62, .025), 72) ADD(length(c - float3(0, 0, .07)) - .055, 13) }
    ADD(length(q - float3(-.74, -.04, 0)) - .13, 85)
""", ""),
    "scooter": ("""
    float3 q = turny(p, .30);
    for (int i = 0; i < 2; i++) { float x = i == 0 ? -.62 : .62; float3 c = q - float3(x, -.58, 0); ADD(hoop(c, .25, .095), 113) ADD(cyl(float3(c.x, c.z, c.y), .14, .075, .03), 86) }
    ADD(egg(q - float3(.48, -.22, 0), float3(.46, .34, .28)), 105) ADD(box(q - float3(.40, .14, 0), float3(.42, .070, .19), .06), 14)
    ADD(box(q - float3(-.08, -.50, 0), float3(.34, .055, .23), .03), 105)
    ADD(bar_(q, float3(-.44, -.50, 0), float3(-.56, .42, 0), .15, .12), 105) ADD(egg(q - float3(-.56, .46, 0), float3(.17, .16, .17)), 105) ADD(length(q - float3(-.70, .45, .03)) - .085, 85)
    ADD(bar_(q, float3(-.56, .60, -.30), float3(-.56, .60, .30), .040, .040), 86) for (int i = 0; i < 2; i++) { float z = i == 0 ? -.34 : .34; ADD(length(q - float3(-.56, .60, z)) - .072, 14) }
    ADD(bar_(q, float3(-.62, -.58, .12), float3(-.50, -.14, .12), .040, .040), 86) ADD(egg(q - float3(-.64, -.28, 0), float3(.24, .12, .20)), 105)
""", ""),
    "tickets": ("""
    float3 q = turny(turnx(p, .12), .24);
    for (int i = 0; i < 2; i++) { float f = float(i); float3 c = turnz(q - float3(-.08 + .16 * f, -.16 + .34 * f, -.10 + .20 * f), .30 - .34 * f); int k = i == 0 ? 105 : 106;
      float card = box(c, float3(.82, .42, .045), .02); card = max(card, .13 - length(c.xy - float2(-.82, 0))); card = max(card, .13 - length(c.xy - float2(.82, 0))); ADD(card, k)
      for (int j = 0; j < 5; j++) { ADD(box(c - float3(.36, -.28 + .14 * float(j), .048), float3(.014, .040, .006), .004), 10) }
      if (i == 1) { for (int j = 0; j < 5; j++) { float a = 1.2566 * float(j); ADD(bar_(c, float3(-.22, 0, .060), float3(-.22 + .22 * sin(a), .22 * cos(a), .060), .075, .012), 104) } } }
""", ""),
    "suitcase": ("""
    float3 q = turny(turnx(p, .14), .32);
    ADD(box(q - float3(0, -.20, 0), float3(.84, .60, .28), .14), 109)
    for (int i = 0; i < 2; i++) { float x = i == 0 ? -.46 : .46; ADD(box(q - float3(x, -.20, 0), float3(.075, .615, .295), .03), 102) ADD(box(q - float3(x, -.04, .30), float3(.11, .085, .020), .01), 13) ADD(length(q - float3(x * 1.5, -.88, .10)) - .095, 14) }
    for (int i = 0; i < 2; i++) { float x = i == 0 ? -.22 : .22; ADD(bar_(q, float3(x, .40, 0), float3(x, .64, 0), .055, .055), 86) }
    ADD(bar_(q, float3(-.22, .66, 0), float3(.22, .66, 0), .085, .085), 102)
    ADD(box(turnz(q - float3(.04, -.44, .30), .25), float3(.17, .12, .010), .006), 10)
""", ""),
    "clothesrail": ("""
    float3 q = turny(p, .30);
    ADD(bar_(q, float3(-.90, .62, 0), float3(.90, .62, 0), .048, .048), 13)
    for (int i = 0; i < 2; i++) { float x = i == 0 ? -.90 : .90; ADD(bar_(q, float3(x, .64, 0), float3(x, -.86, 0), .050, .050), 13) ADD(bar_(q, float3(x, -.86, -.28), float3(x, -.86, .28), .060, .060), 13) }
    for (int i = 0; i < 3; i++) { float3 c = turny(q - float3(-.50 + .50 * float(i), .10, 0), .60); int k = i == 0 ? 106 : (i == 1 ? 104 : 79);
      ADD(hoop(c - float3(0, .56, 0), .085, .018), 86) ADD(bar_(c, float3(0, .48, 0), float3(0, .39, 0), .018, .018), 86) ADD(bar_(c, float3(0, .40, 0), float3(-.28, .24, 0), .025, .025), 18) ADD(bar_(c, float3(0, .40, 0), float3(.28, .24, 0), .025, .025), 18)
      { float wide = .24 + .16 * clamp((.20 - c.y) / .80, 0.0, 1.0); ADD(max(max(max(abs(c.x) - wide, abs(c.z) - .065), max(c.y - .28 + .35 * abs(c.x), -.62 - c.y)), .12 - length(c.xy - float2(0, .31))) * .8, k) }
      ADD(bar_(c, float3(-.20, .14, 0), float3(-.35, -.08, 0), .085, .070), k) ADD(bar_(c, float3(.20, .14, 0), float3(.35, -.08, 0), .085, .070), k) }
""", ""),
    "cloche": ("""
    float3 q = turny(turnx(p, .28), .10);
    ADD(cyl(q - float3(0, -.62, 0), .98, .050, .025), 86) ADD(ringy(q - float3(0, -.56, 0), .92, .035), 86)
    { float3 c = q - float3(0, -.52, 0); float dome = max(egg(c, float3(.80, .84, .80)), -c.y); ADD(dome, 86) }
    ADD(ringy(q - float3(0, -.50, 0), .80, .045), 13)
    ADD(cyl(q - float3(0, .36, 0), .075, .060, .02), 13) ADD(length(q - float3(0, .50, 0)) - .130, 13)
""", ""),
    "noodlebowl": ("""
    float3 q = turny(turnx(p, .46), .16);
    { float3 c = q - float3(0, -.14, 0); float bowl = max(egg(c, float3(.90, .66, .90)), c.y); bowl = max(bowl, -egg(c - float3(0, .06, 0), float3(.80, .58, .80))); ADD(bowl, 72) ADD(ringy(c, .85, .055), 13) }
    ADD(cyl(q - float3(0, -.78, 0), .38, .070, .03), 72)
    ADD(cyl(q - float3(0, -.26, 0), .76, .040, .02), 23)
    for (int i = 0; i < 5; i++) { float3 c = q - float3(-.24 + .10 * float(i), -.20 + .014 * float(i), .08 + .07 * float(i % 3)); ADD(ringy(c, .30 + .030 * float(i % 2), .040), 26) }
    ADD(egg(q - float3(.36, -.16, .20), float3(.20, .085, .20)), 71) ADD(egg(q - float3(.36, -.085, .20), float3(.095, .055, .095)), 104)
    for (int i = 0; i < 3; i++) { ADD(egg(q - float3(-.44 + .14 * float(i), -.14, .30 - .10 * float(i % 2)), float3(.12, .050, .085)), 82) }
    for (int i = 0; i < 2; i++) { float z = -.20 - .15 * float(i); ADD(bar_(q, float3(-.98, .16, z + .10), float3(.92, .40, z - .10), .028, .040), 18) }
""", ""),
    "armchair": ("""
    float3 q = turny(turnx(p, .18), .42);
    ADD(box(q - float3(0, .24, -.34), float3(.62, .62, .17), .16), 79)
    ADD(box(q - float3(0, -.36, .04), float3(.56, .18, .46), .12), 79) ADD(box(q - float3(0, -.16, .12), float3(.46, .11, .40), .10), 110)
    for (int i = 0; i < 2; i++) { float x = i == 0 ? -.66 : .66; ADD(box(q - float3(x, -.18, .02), float3(.14, .34, .50), .12), 79)
      for (int j = 0; j < 2; j++) { float z = j == 0 ? -.36 : .40; ADD(bar_(q, float3(x, -.52, z), float3(x * 1.08, -.90, z * 1.08), .075, .045), 11) } }
    ADD(bar_(q, float3(.66, .14, .46), float3(.78, -.14, .58), .010, .010), 16)
    { float3 c = turnz(q - float3(.80, -.34, .60), -.20); float tag = max(box(c, float3(.17, .24, .022), .012), (c.y - .24 + abs(c.x) * .9) * .7); tag = max(tag, .045 - length(c.xy - float2(0, .11))); ADD(tag, 104) }
""", ""),
    "grocerybag": ("""
    float3 q = turny(turnx(p, .12), .30);
    ADD(box(q - float3(0, -.42, 0), float3(.62, .52, .36), .05), 30) ADD(box(q - float3(0, .11, 0), float3(.65, .045, .39), .02), 30)
    ADD(bar_(q, float3(-.30, .06, -.08), float3(-.48, .84, -.08), .15, .12), 23) for (int i = 0; i < 3; i++) { float3 c = q - float3(-.33 - .045 * float(i), .26 + .20 * float(i), .035); ADD(bar_(c, float3(-.08, 0, 0), float3(.06, .05, 0), .022, .022), 102) }
    ADD(bar_(q, float3(.02, .00, -.10), float3(.04, .56, -.10), .06, .06), 108) for (int i = 0; i < 4; i++) { float a = 1.5708 * float(i); ADD(length(q - float3(.04 + .14 * sin(a), .66 + .10 * cos(a), -.10)) - .15, 82) } ADD(length(q - float3(.04, .70, -.04)) - .17, 82)
    ADD(length(q - float3(.34, .26, .12)) - .23, 84) ADD(length(q - float3(-.06, .20, .18)) - .17, 109)
    ADD(bar_(q, float3(.44, .14, -.14), float3(.66, .66, -.14), .12, .030), 83)
    ADD(cyl(float3(q.x, q.z - .37, q.y + .40), .22, .014, .006), 10) ADD(egg(turnz(q - float3(0, -.40, .40), .7), float3(.14, .075, .020)), 82)
""", ""),
    "ledger": ("""
    float3 q = turny(turnx(p, .52), .18);
    ADD(box(q - float3(0, -.34, 0), float3(1.00, .075, .70), .03), 37)
    for (int i = 0; i < 2; i++) { float s = i == 0 ? -1.0 : 1.0; float3 c = q - float3(.47 * s, -.22, 0); float lift = .07 * sin(clamp((c.x * s + .46) * 2.6, 0.0, 3.14159)); ADD(box(c - float3(0, lift, 0), float3(.45, .055, .63), .02) * .8, 10)
      for (int j = 0; j < 5; j++) { ADD(box(c - float3(-.04 * s, lift + .056, -.40 + .20 * float(j)), float3(.34, .006, .012), .004), 105) } }
    ADD(bar_(q, float3(0, -.16, -.62), float3(0, -.16, .62), .022, .022), 16)
    ADD(bar_(q, float3(.10, .02, .46), float3(.86, .30, -.22), .062, .062), 105) ADD(bar_(q, float3(.10, .02, .46), float3(-.04, -.03, .58), .060, .010), 13) ADD(bar_(q, float3(.86, .30, -.22), float3(.98, .345, -.32), .068, .068), 13)
""", ""),
    "clapperboard": ("""
    float3 q = turny(turnx(p, .10), .24);
    ADD(box(q - float3(0, -.30, 0), float3(.86, .56, .085), .03), 105)
    for (int j = 0; j < 2; j++) { ADD(box(q - float3(0, -.18 - .28 * float(j), .09), float3(.72, .012, .008), .004), 10) }
    ADD(box(q - float3(-.20, -.66, .09), float3(.012, .17, .008), .004), 10) ADD(box(q - float3(.26, -.66, .09), float3(.012, .17, .008), .004), 10)
    for (int j = 0; j < 2; j++) { float3 c = j == 0 ? q - float3(0, .36, .01) : turnz(q - float3(-.84, .50, .01), .36) - float3(.84, .10, 0); ADD(box(c, float3(.86, .100, .095), .02), 105)
      for (int i = 0; i < 4; i++) { float x = -.62 + .42 * float(i); ADD(max(box(c - float3(0, 0, .012), float3(.86, .085, .095), .01), (abs(c.x - x - c.y * .8) - .095) * .75), 71) } }
    ADD(length(q - float3(-.80, .44, .12)) - .075, 86)
""", ""),
    "safe": ("""
    float3 q = turny(turnx(p, .14), .34);
    ADD(box(q - float3(0, -.04, 0), float3(.78, .76, .50), .12), 79)
    ADD(box(q - float3(0, -.04, .49), float3(.60, .58, .050), .035), 86)
    { float3 c = q - float3(-.10, -.02, .58); ADD(cyl(float3(c.x, c.z, c.y), .27, .060, .025), 14) ADD(hoop(c - float3(0, 0, .05), .25, .024), 13)
      for (int i = 0; i < 8; i++) { float a = .7854 * float(i); ADD(length(c - float3(.19 * sin(a), .19 * cos(a), .065)) - .022, 10) } ADD(cyl(float3(c.x, c.z - .08, c.y), .085, .060, .025), 13) }
    ADD(bar_(q, float3(.36, .18, .62), float3(.36, -.22, .62), .055, .055), 13)
    for (int i = 0; i < 2; i++) { float x = i == 0 ? -.56 : .56; ADD(box(q - float3(x, -.86, .24), float3(.13, .075, .13), .03), 14) }
""", ""),
    "lipstick": ("""
    float3 q = turny(turnx(p, .16), .22);
    { float3 c = q - float3(-.42, 0, .10); ADD(cyl(c - float3(0, -.56, 0), .27, .36, .04), 14) ADD(cyl(c - float3(0, -.14, 0), .23, .10, .02), 13) ADD(cyl(c - float3(0, .12, 0), .19, .18, .02), 13)
      ADD(max(cyl(c - float3(0, .52, 0), .165, .30, .04), (c.y - .60 - c.x * .9) * .7), 106) }
    { float3 c = q - float3(.46, -.62, -.04); ADD(cyl(c, .46, .075, .04), 103) ADD(cyl(c - float3(0, .075, 0), .36, .012, .006), 34) }
    { float3 c = turnx(q - float3(.46, -.06, -.46), -.12); ADD(cyl(float3(c.x, c.z, c.y), .46, .050, .03), 103) ADD(cyl(float3(c.x, c.z - .055, c.y), .37, .014, .006), 20) }
""", ""),
    "satchel": ("""
    float3 q = turny(turnx(p, .12), .28);
    ADD(box(q - float3(0, -.24, 0), float3(.78, .56, .30), .14), 105)
    ADD(box(q - float3(0, .04, .10), float3(.80, .32, .26), .13), 106)
    for (int i = 0; i < 2; i++) { float x = i == 0 ? -.38 : .38; ADD(box(q - float3(x, -.22, .36), float3(.075, .40, .020), .012), 104) ADD(box(q - float3(x, -.40, .39), float3(.11, .085, .016), .01), 13) ADD(box(q - float3(x, -.40, .40), float3(.050, .032, .016), .006), 104) }
    ADD(max(hoop(q - float3(0, .34, 0), .30, .060), .30 - q.y), 104)
    ADD(box(q - float3(0, -.62, .31), float3(.40, .14, .030), .03), 106)
    ADD(bar_(q, float3(.52, .20, -.08), float3(.70, .76, -.08), .065, .065), 104) ADD(bar_(q, float3(.70, .76, -.08), float3(.75, .92, -.08), .065, .010), 18)
""", ""),
    "steering": ("""
    float3 q = turny(turnx(p, -.22), .28);
    ADD(hoop(q, .82, .135), 18)
    for (int i = 0; i < 3; i++) { float a = i == 0 ? 3.14159 : (i == 1 ? 1.5708 : -1.5708); ADD(bar_(q, float3(0, 0, -.06), float3(.76 * sin(a), .76 * cos(a), 0), .130, .085), 86) }
    ADD(cyl(float3(q.x, q.z - .02, q.y), .30, .090, .05), 14) ADD(hoop(q - float3(0, 0, .12), .17, .024), 86)
    ADD(box(q - float3(0, .83, .12), float3(.075, .12, .035), .02), 72)
""", ""),
    "coinjar": ("""
    float3 q = turny(turnx(p, .24), .20);
    for (int j = 0; j < 4; j++) { for (int i = 0; i < 5; i++) { float a = 1.2566 * float(i) + .6 * float(j); float3 c = q - float3(.33 * sin(a), -.72 + .15 * float(j) + .03 * float(i % 2), .33 * cos(a)); ADD(cyl(turnz(c, .18 * sin(a * 3.0)), .24, .040, .015), 13) } }
    ADD(ringy(q - float3(0, -.86, 0), .66, .035), 86) ADD(ringy(q - float3(0, .26, 0), .66, .035), 86)
    { float3 c = q - float3(0, -.30, 0); ADD(max(max(cyl(c, .66, .58, .03), -cyl(c - float3(0, .10, 0), .62, .66, .02)), c.z + .12) * .9, 71) }
    ADD(ringy(q - float3(0, .34, 0), .56, .055), 86) ADD(cyl(q - float3(0, .50, 0), .58, .100, .04), 72)
    { float3 c = q - float3(.54, -.74, .56); ADD(cyl(float3(c.x, c.z, c.y), .25, .048, .018), 13) ADD(hoop(c - float3(0, 0, .055), .15, .018), 111) }
""", ""),
    "blackboard": ("""
    float3 q = turny(p, .26);
    ADD(box(q - float3(0, .18, 0), float3(.94, .66, .060), .02), 18) ADD(box(q - float3(0, .18, .055), float3(.82, .54, .016), .006), 14)
    ADD(box(q - float3(0, -.52, .11), float3(.94, .035, .11), .012), 18) ADD(box(q - float3(.40, -.46, .14), float3(.14, .030, .030), .014), 71) ADD(box(q - float3(.08, -.46, .14), float3(.11, .030, .030), .014), 104)
    for (int i = 0; i < 2; i++) { float x = i == 0 ? -.66 : .66; ADD(bar_(q, float3(x * .8, -.50, 0), float3(x, -1.00, .20), .050, .050), 11) }
    { float3 c = q - float3(-.42, .36, .075); ADD(hoop(c, .12, .022), 104) for (int i = 0; i < 8; i++) { float a = .7854 * float(i); ADD(bar_(c, float3(.18 * sin(a), .18 * cos(a), 0), float3(.26 * sin(a), .26 * cos(a), 0), .020, .020), 104) } }
    ADD(bar_(q, float3(-.02, -.20, .075), float3(-.02, .12, .075), .022, .022), 71) ADD(bar_(q, float3(.52, -.20, .075), float3(.52, .12, .075), .022, .022), 71) ADD(bar_(q, float3(-.10, .10, .075), float3(.25, .40, .075), .022, .022), 71) ADD(bar_(q, float3(.25, .40, .075), float3(.60, .10, .075), .022, .022), 71) ADD(bar_(q, float3(-.02, -.20, .075), float3(.52, -.20, .075), .022, .022), 71)
""", ""),
}
