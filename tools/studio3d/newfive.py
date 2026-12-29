"""The new look, twenty more: real things with material and light, each for one app.
A thing: (shape, look of its own ids from 100 on). No shape writes to a part of a point (q.xy = ...): turn_ builds it whole."""
from newfour import STUFF as BASE

MORE = """
static float3 turnz(float3 q, float a) { float2 t = rot(float2(q.x, q.y), a); return float3(t.x, t.y, q.z); }
static float3 turny(float3 q, float a) { float2 t = rot(float2(q.x, q.z), a); return float3(t.x, q.y, t.y); }
static float3 turnx(float3 q, float a) { float2 t = rot(float2(q.y, q.z), a); return float3(q.x, t.x, t.y); }
static Look five_(int k, float3 p, float3 n) { Look m = shiny(0x808080);
    if (k == 100) { m = dull(p * 3, 0xD2341C); m.col *= .88 + .20 * grain_(p * 30); }          // kite paper, vermilion
    else if (k == 101) m = shiny(0xE9DFC6, .15);                  // bone
    else if (k == 102) { m = dull(p * 3, 0x6E3B1C); m.col *= .70 + .60 * grain_(p * 34); m.coat = .35; m.coatrough = .25; }   // leather
    else if (k == 103) { m = shiny(0xE8899A, .14); }              // glazed pink
    else if (k == 116) m = dull(p, 0x2A2C30);
    else if (k == 117) { m = dull(p * 3, 0x868C96); m.col *= .92 + .10 * grain_(p * 30); }
    else if (k == 104) m = shiny(0xE8A80E, .03);                  // yellow ball
    else if (k == 105) m = shiny(0x1746A8, .03);                  // blue ball
    else if (k == 106) m = shiny(0xA8120C, .03);                  // red ball
    else if (k == 107) m = shiny(0x4A1670, .03);                  // purple ball
    else if (k == 108) m = shiny(0x0E6B2E, .03);                  // green ball
    else if (k == 109) m = shiny(0xD85A0A, .03);                  // orange ball
    else if (k == 110) { m = dull(p * 2, 0xD9C39A); m.col *= .86 + .24 * grain_(p * 22); }     // goat skin
    else if (k == 111) { m = steel(lin(0xB86A3C), .16); m.col *= .82 + .36 * noise(float3(p.x * 30, p.y * 6, p.z * 30)); m.glow = lin(0xB86A3C) * .07; }   // copper
    else if (k == 112) { m = dull(p * 3, 0x3E5C2A); m.col *= .78 + .22 * abs(sin(p.x * 90)) + .22 * abs(sin(p.y * 90)); }   // olive canvas
    else if (k == 113) m = dull(p * 4, 0x121214);                 // black paste and rubber
    else if (k == 114) m = shiny(0x2D6B8F, .14);                  // petrol enamel
    else if (k == 115) { m = dull(p, 0xEADFC2); float g = step(.92, fract(p.x * 4.0)) + step(.92, fract(p.y * 4.0)); m.col = mix(m.col, lin(0x4A7A8C), clamp(g, 0.0, 1.0) * .8); }   // map paper
    m.glow += float3(.13, .17, .25) * pow(1 - clamp(abs(n.z), 0.0, 1.0), 2.5);
    return m; }
"""

# the wood grain turned a little, so that it shows no squares (only in this batch)
STUFF = BASE.replace("noise(float3(p.x * 3, p.y * 34, p.z * 34))", "noise(float3(p.x * 3 + p.y * 2, p.y * 34 + p.z * 11, p.z * 34 - p.y * 9))").replace("static Look stuff(float id", MORE + "\nstatic Look stuff(float id", 1).replace(
    "if (k >= 70) return four_(k, p, n);", "if (k >= 100) return five_(k, p, n);\n    if (k >= 70) return four_(k, p, n);", 1)

THINGS = {
    "kite": ("""
    float3 q = turnz(p - float3(.06, .14, -.10), .30);
    { float d = max(abs(q.x) / .64 + (q.y - .18) / .66 - 1, abs(q.x) / .64 - (q.y - .18) / 1.00 - 1) * .42; float sheet = max(d, abs(q.z - .10 * q.x * q.x) - .022); if (q.x * (q.y - .18) > 0) { ADD(sheet * .8, 100) } else { ADD(sheet * .8, 10) } }
    ADD(bar_(q, float3(0, .82, .05), float3(0, -.80, .05), .030, .030), 18) ADD(bar_(q, float3(-.62, .18, .09), float3(.62, .18, .09), .030, .030), 18)
    { float3 last = float3(0, -.80, .05); for (int i = 1; i <= 9; i++) { float t = float(i) / 9.0; float3 next_ = float3(.26 * sin(t * 3.6), -.80 - .46 * t, .05); ADD(bar_(q, last, next_, .014, .014), 35) last = next_; } }
    for (int i = 0; i < 3; i++) { float t = .30 + .33 * float(i); float3 c = float3(.26 * sin(t * 3.6), -.80 - .46 * t, .06); float3 b = q - c; ADD(egg(b - float3(.085, 0, 0), float3(.095, .045, .035)), i == 1 ? 104 : 70) ADD(egg(b + float3(.085, 0, 0), float3(.095, .045, .035)), i == 1 ? 104 : 70) ADD(length(b) - .032, 71) }
""", ""),
    "stamp": ("""
    float3 q = turny(turnx(p, .34), .42); q.z += .10;
    ADD(box(q - float3(-.14, -.52, 0), float3(.46, .16, .46), .05), 11) ADD(box(q - float3(-.14, -.73, 0), float3(.43, .055, .43), .02), 72)
    ADD(cyl(q - float3(-.14, -.30, 0), .30, .07, .03), 13) ADD(cyl(q - float3(-.14, -.02, 0), .15, .25, .04), 11) ADD(egg(q - float3(-.14, .42, 0), float3(.30, .34, .30)), 11) ADD(ringy(q - float3(-.14, .20, 0), .17, .035), 13)
    ADD(box(q - float3(.66, -.76, .12), float3(.26, .060, .34), .03), 13) ADD(box(q - float3(.66, -.68, .12), float3(.21, .030, .29), .02), 72)
""", ""),
    "pole": ("""
    float3 q = turny(p, .34); q.z += .40;
    ADD(bar_(q, float3(0, -.92, 0), float3(0, .92, 0), .11, .085), 18) ADD(egg(q - float3(0, -.92, 0), float3(.46, .12, .34)), 82)
    for (int i = 0; i < 2; i++) { float y = .66 - .40 * float(i); float len = .78 - .14 * float(i); ADD(box(q - float3(0, y, .08), float3(len, .060, .060), .02), 18)
      for (int j = 0; j < 4; j++) { float x = (float(j) - 1.5) * len * .56; ADD(egg(q - float3(x, y + .14, .08), float3(.075, .11, .075)), 70) ADD(ringy(q - float3(x, y + .11, .08), .078, .020), 71) } }
    
    ADD(bar_(q, float3(-.40, .60, .10), float3(0, .24, .08), .028, .028), 36) ADD(bar_(q, float3(.40, .60, .10), float3(0, .24, .08), .028, .028), 36)
""", ""),
    "abacus": ("""
    float3 q = turny(turnx(p, .24), .24); q.z += .15;
    { float outer = box(q, float3(.96, .80, .12), .05); float inner = box(q, float3(.81, .65, .30), .03); ADD(max(outer, -inner), 18) }
    ADD(box(q - float3(0, .22, 0), float3(.83, .045, .08), .02), 11)
    for (int i = 0; i < 5; i++) { float x = -.62 + .31 * float(i); ADD(bar_(q, float3(x, -.68, 0), float3(x, .68, 0), .022, .022), 13)
      int c = i % 2 == 0 ? 72 : 70;
      for (int j = 0; j < 5; j++) { float y = -.585 + .115 * float(j) + (j >= 2 + i % 3 ? .085 : 0.0); ADD(egg(q - float3(x, y, 0), float3(.145, .058, .125)), c) }
      for (int j = 0; j < 2; j++) { float y = .32 + .112 * float(j) + (j == 1 || i % 2 == 0 ? .085 : 0.0); ADD(egg(q - float3(x, y, 0), float3(.145, .058, .125)), c) } }
    for (int i = 0; i < 4; i++) { float3 c = float3(i % 2 == 0 ? -.89 : .89, i < 2 ? -.73 : .73, .13); ADD(length(q - c) - .048, 13) }
""", ""),
    "musicbox": ("""
    float3 q = turny(turnx(p, .34), .17);
    ADD(box(q - float3(0, -.42, 0), float3(.66, .34, .48), .06), 92 - 92 + 18) ADD(box(q - float3(0, -.42, .49), float3(.52, .22, .012), .02), 11)
    ADD(box(q - float3(0, -.05, 0), float3(.68, .030, .50), .02), 13)
    ADD(cyl(float3(q.y - .24, q.x, q.z), .24, .48, .03), 13) for (int i = 0; i < 26; i++) { float a = 2.4 * float(i); float x = -.42 + .034 * float(i); ADD(length(q - float3(x, .24 + .245 * cos(a), .245 * sin(a))) - .030, 86) }
    for (int i = 0; i < 2; i++) { float x = i == 0 ? -.54 : .54; ADD(box(q - float3(x, .12, 0), float3(.040, .16, .09), .02), 86) }
    { float3 lid_ = turnx(q - float3(0, -.02, -.50), -.30); ADD(box(lid_ - float3(0, .50, -.04), float3(.68, .50, .045), .03), 18) ADD(box(lid_ - float3(0, .50, .010), float3(.54, .36, .010), .02), 70) }
    ADD(bar_(q, float3(.66, -.30, 0), float3(.90, -.30, 0), .045, .045), 13) ADD(bar_(q, float3(.90, -.30, 0), float3(.90, -.02, .06), .038, .038), 13) ADD(length(q - float3(.90, .02, .07)) - .095, 72)
""", ""),
    "wheel": ("""
    float3 q = turny(p, .20); q.z += .20;
    { float3 c = q - float3(-.30, -.36, 0); ADD(hoop(c, .52, .085), 113) ADD(hoop(c, .43, .040), 104) ADD(cyl(float3(c.x, c.z, c.y), .11, .09, .02), 86)
      for (int i = 0; i < 6; i++) { float a = 1.0472 * float(i) + .2; ADD(bar_(c, float3(0), float3(.44 * cos(a), .44 * sin(a), 0), .030, .030), 86) } }
    ADD(bar_(q, float3(-.30, -.36, .14), float3(.52, .72, .14), .060, .060), 86) ADD(box(turnz(q - float3(.04, .09, .16), -.65), float3(.11, .17, .085), .04), 104) ADD(box(turnz(q - float3(.04, .09, .25), -.65), float3(.075, .075, .012), .01), 14)
    ADD(bar_(q, float3(.52, .72, .14), float3(.86, .80, .14), .080, .080), 14) ADD(bar_(q, float3(.52, .72, .14), float3(.36, .52, .14), .080, .080), 14)
""", ""),
    "divinghelmet": ("""
    float3 q = turny(p, .34);
    ADD(egg(q - float3(0, .16, 0), float3(.68, .68, .66)), 13) ADD(cyl(q - float3(0, -.48, 0), .52, .11, .04), 111) ADD(egg(q - float3(0, -.72, 0), float3(.84, .24, .66)), 13)
    for (int i = 0; i < 10; i++) { float a = .6283 * float(i); ADD(length(q - float3(.70 * sin(a), -.62, .56 * cos(a))) - .055, 111) }
    { float3 f = q - float3(0, .18, .66); ADD(hoop(f, .30, .075), 111) ADD(egg(f + float3(0, 0, .06), float3(.29, .29, .12)), 96) ADD(box(f - float3(0, 0, .06), float3(.29, .022, .022), .01), 111) ADD(box(f - float3(0, 0, .06), float3(.022, .29, .022), .01), 111)
      for (int i = 0; i < 6; i++) { float a = 1.0472 * float(i) + .5; ADD(length(f - float3(.30 * cos(a), .30 * sin(a), .075)) - .035, 13) } }
    for (int i = 0; i < 2; i++) { float side = i == 0 ? -1.0 : 1.0; float3 s = q - float3(side * .66, .22, .08); ADD(hoop(turny(s, 1.35 * side), .17, .055), 111) ADD(egg(s, float3(.07, .15, .15)), 20) }
    ADD(cyl(q - float3(0, .86, 0), .13, .10, .03), 111)
""", ""),
    "billiards": ("""
    float3 q = turnx(p, .55);
    for (int r = 0; r < 4; r++) { for (int i = 0; i <= r; i++) { float3 c = float3((float(i) - .5 * float(r)) * .39, .40 - .337 * float(r), 0); int k = (r * 3 + i * 2 + r / 2) % 6; ADD(length(q - c) - .190, 104 + k) ADD(length(q - c - float3(-.06, .07, .160)) - .042, 71) } }
    for (int i = 0; i < 3; i++) { float3 a = i == 0 ? float3(0, .84, -.06) : (i == 1 ? float3(-.99, -.82, -.06) : float3(.99, -.82, -.06)); float3 b = i == 0 ? float3(-.99, -.82, -.06) : (i == 1 ? float3(.99, -.82, -.06) : float3(0, .84, -.06)); ADD(bar_(q, a, b, .070, .070), 18) }
""", ""),
    "accordion": ("""
    float3 q = turny(turnx(p, .16), .22);
    { float fold = .055 * abs(fract(q.x * 6.5) - .5) * 4; ADD(box(q, float3(.40, .62 - fold, .34 - fold), .02) * .6, 70) }
    for (int i = 0; i < 2; i++) { float side = i == 0 ? -1.0 : 1.0; ADD(box(q - float3(side * .62, 0, 0), float3(.24, .74, .40), .09), 72) ADD(box(q - float3(side * .40, 0, 0), float3(.035, .68, .37), .015), 13) }
    for (int i = 0; i < 9; i++) { float y = .52 - .13 * float(i); ADD(box(q - float3(.68, y, .42), float3(.13, .055, .05), .018), 71) if (i % 3 != 2) { ADD(box(q - float3(.62, y - .065, .47), float3(.085, .032, .035), .012), 14) } }
    for (int i = 0; i < 5; i++) { for (int j = 0; j < 2; j++) { ADD(length(q - float3(-.70 + .15 * float(j), .40 - .19 * float(i), .41)) - .050, 101) } }
    ADD(bar_(q, float3(-.82, .66, .26), float3(-.96, 0, .34), .045, .045), 102) ADD(bar_(q, float3(-.96, 0, .34), float3(-.82, -.66, .26), .045, .045), 102)
""", ""),
    "drawers": ("""
    float3 q = turny(turnx(p, .22), .15);
    ADD(box(q, float3(.66, .76, .44), .04), 11) ADD(box(q - float3(0, .80, 0), float3(.72, .045, .50), .02), 18) ADD(box(q - float3(0, -.80, 0), float3(.72, .055, .50), .02), 18)
    for (int i = 0; i < 2; i++) { for (int j = 0; j < 3; j++) { float3 c = float3(i == 0 ? -.31 : .31, .48 - .46 * float(j), .45); if (i == 1 && j == 1) { c.z = .76; ADD(box(q - float3(.31, -.04, .56), float3(.25, .16, .22), .02), 18) for (int t = 0; t < 5; t++) { ADD(box(q - float3(.31, .14 + .012 * float(t % 2), .44 + .065 * float(t)), float3(.22, .11, .010), .006), t == 2 ? 70 : 10) } }
      ADD(box(q - c, float3(.27, .19, .030), .02), 18) ADD(box(q - c - float3(0, .06, .038), float3(.12, .055, .010), .006), 10) ADD(box(q - c - float3(0, -.07, .05), float3(.09, .028, .028), .02), 13) } }
""", ""),
    "rucksack": ("""
    float3 q = turny(p, .36);
    ADD(box(q - float3(0, -.14, 0), float3(.54, .66, .32), .24), 112) ADD(box(q - float3(0, .46, .06), float3(.56, .22, .34), .18), 112)
    ADD(box(q - float3(0, -.40, .32), float3(.38, .27, .10), .09), 112) ADD(box(q - float3(0, -.19, .37), float3(.40, .075, .09), .05), 102)
    for (int i = 0; i < 2; i++) { float x = i == 0 ? -.24 : .24; ADD(box(q - float3(x, .12, .40), float3(.055, .34, .030), .02), 102) ADD(box(q - float3(x, -.06, .44), float3(.085, .065, .022), .02), 13) }
    ADD(hoop(q - float3(0, .74, -.02), .17, .050), 102)
    ADD(box(q - float3(.60, -.48, 0), float3(.14, .28, .24), .09), 112)
    ADD(bar_(q, float3(.58, -.50, .06), float3(.80, .62, .10), .13, .13), 115) ADD(egg(q - float3(.805, .65, .10), float3(.10, .05, .10)), 10) ADD(ringy(turnz(q - float3(.69, .06, .08), .18), .135, .028), 72)
""", ""),
    "lockers": ("""
    float3 q = turny(turnx(p, .20), .42);
    ADD(box(q, float3(.74, .80, .34), .05), 114) ADD(box(q - float3(0, .88, .02), float3(.84, .095, .46), .04), 72) ADD(box(q - float3(0, -.86, 0), float3(.70, .060, .30), .02), 14)
    for (int i = 0; i < 3; i++) { for (int j = 0; j < 3; j++) { float3 c = float3(-.47 + .47 * float(i), .50 - .50 * float(j), .35); if (i == 1 && j == 1) { ADD(box(q - c + float3(0, 0, .02), float3(.20, .21, .012), .006), 14) ADD(box(q - c - float3(0, -.06, .06), float3(.14, .13, .14), .02), 30) ADD(box(q - c - float3(0, -.06, .205), float3(.022, .132, .006), .004), 35) ADD(box(turny(q - c - float3(-.24, 0, .18), 1.15), float3(.20, .21, .020), .012), 71) } else { ADD(box(q - c, float3(.20, .21, .030), .02), 71) ADD(box(q - c - float3(.11, 0, .040), float3(.025, .070, .022), .015), 13) } } }
""", ""),
    "trike": ("""
    float3 q = turny(p, .24); q.z += .40;
    for (int i = 0; i < 3; i++) { float3 c = i == 0 ? float3(.62, -.56, 0) : float3(-.56, -.60, i == 1 ? .30 : -.30); float r = i == 0 ? .33 : .29; float3 s = q - c; ADD(hoop(s, r, .055), 113) ADD(hoop(s, r - .065, .022), 86) ADD(length(s) - .065, 86)
      for (int j = 0; j < 4; j++) { float a = .7854 * float(j); ADD(bar_(s, float3(-r * cos(a), -r * sin(a), 0) * .84, float3(r * cos(a), r * sin(a), 0) * .84, .013, .013), 86) } }
    ADD(box(q - float3(-.50, -.08, 0), float3(.44, .28, .36), .04), 18) for (int j = 0; j < 2; j++) { ADD(box(q - float3(-.50, -.18 + .20 * float(j), .37), float3(.45, .030, .012), .008), 11) }
    ADD(box(q - float3(-.62, .34, 0), float3(.19, .14, .22), .03), 30) ADD(box(q - float3(-.30, .28, .06), float3(.11, .085, .16), .02), 70)
    ADD(bar_(q, float3(-.10, -.34, 0), float3(.24, -.48, 0), .050, .050), 72) ADD(bar_(q, float3(.24, -.48, 0), float3(.14, .14, 0), .050, .050), 72) ADD(bar_(q, float3(.24, -.48, 0), float3(.52, .18, 0), .050, .050), 72) ADD(bar_(q, float3(.62, -.56, 0), float3(.46, .42, 0), .045, .045), 72)
    ADD(egg(q - float3(.12, .21, 0), float3(.17, .065, .11)), 102) ADD(bar_(q, float3(.46, .42, -.22), float3(.46, .42, .22), .040, .040), 86) ADD(bar_(q, float3(.46, .42, .12), float3(.46, .42, .24), .060, .060), 14) ADD(length(q - float3(.24, -.48, .08)) - .10, 86)
""", ""),
    "floodlight": ("""
    float3 q = turny(p, .30); q.z += .40;
    ADD(bar_(q, float3(0, -.90, 0), float3(0, .10, 0), .12, .075), 36) ADD(egg(q - float3(0, -.90, 0), float3(.44, .12, .34)), 92)
    
    { float3 s = turnx(q - float3(0, .46, .04), -.18); ADD(box(s, float3(.84, .46, .10), .05), 14)
      for (int i = 0; i < 4; i++) { for (int j = 0; j < 2; j++) { float3 c = s - float3(-.57 + .38 * float(i), .20 - .40 * float(j), .11); ADD(cyl(float3(c.x, c.z, c.y), .165, .045, .02), 86) ADD(egg(c - float3(0, 0, .04), float3(.125, .125, .05)), 85) } } }
""", ""),
    "piggy": ("""
    float3 q = turny(p, .42);
    ADD(egg(q - float3(-.06, -.12, 0), float3(.76, .58, .56)), 103)
    { float3 h_ = q - float3(.54, .10, .06); ADD(egg(h_, float3(.36, .34, .36)), 103) ADD(cyl(float3(h_.y + .05, h_.x - .34, h_.z), .165, .09, .045), 103) for (int i = 0; i < 2; i++) { float s = i == 0 ? -1.0 : 1.0; ADD(egg(h_ - float3(.435, -.05, s * .055), float3(.025, .045, .030)), 113) ADD(length(h_ - float3(.24, .11, s * .22 + .06)) - .045, 14) ADD(egg(turnz(h_ - float3(-.06, .35, s * .19), -.35), float3(.10, .18, .055)), 103) } }
    for (int i = 0; i < 4; i++) { float3 c = float3(i < 2 ? -.48 : .30, -.66, i % 2 == 0 ? .28 : -.28); ADD(cyl(q - c, .14, .17, .05), 103) }
    ADD(box(q - float3(-.14, .45, 0), float3(.20, .030, .045), .02), 113) ADD(cyl(float3(q.x + .12, q.z, q.y - .68), .22, .035, .012), 13) ADD(cyl(float3(q.x + .12, q.z, q.y - .68), .14, .045, .008), 104)
    ADD(hoop(q - float3(-.86, -.04, 0), .10, .035), 103)
""", ""),
    "tabla": ("""
    float3 q = turnx(p, .52);
    for (int i = 0; i < 2; i++) { float metal = i == 0 ? 0.0 : 1.0; float3 c = q - (i == 0 ? float3(-.50, -.10, .06) : float3(.47, -.12, -.06)); float top = i == 0 ? .40 : .32; float rad = i == 0 ? .34 : .47;
      if (i == 0) { float t = clamp((c.y + .56) / .96, 0.0, 1.0); ADD(max(length(c.xz) - mix(.40, .34, t), abs(c.y + .08) - .48) * .85, 11) for (int j = 0; j < 8; j++) { float a = .7854 * float(j) + .25; ADD(cyl(c - float3(.40 * sin(a), -.14, .40 * cos(a)), .058, .12, .02), 18) } }
      else { float d = max(egg(c - float3(0, -.02, 0), float3(.52, .56, .52)), c.y - .32); ADD(d * .85, 86) }
      ADD(cyl(c - float3(0, top, 0), rad, .030, .012), 110) ADD(ringy(c - float3(0, top, 0), rad, .050), 101) ADD(ringy(c - float3(0, top - .055, 0), rad + .012, .030), 102)
      { float3 spot = i == 0 ? float3(0, top + .034, 0) : float3(.14, top + .034, -.14); ADD(cyl(c - spot, rad * .44, .014, .006), 113) }
      for (int j = 0; j < 12; j++) { float a = .5236 * float(j); ADD(bar_(c, float3((rad + .02) * sin(a), top - .05, (rad + .02) * cos(a)), float3(.30 * sin(a + .26), -.50, .30 * cos(a + .26)), .014, .014), 102) }
      ADD(ringy(c - float3(0, -.57, 0), .32, .085), 73) }
""", ""),
    "rickshaw": ("""
    float3 q = turny(p, -.46);
    ADD(box(q - float3(-.14, -.34, 0), float3(.60, .24, .42), .13), 82) ADD(box(q - float3(.44, -.24, 0), float3(.12, .26, .22), .10), 82)
    ADD(box(q - float3(-.14, .60, 0), float3(.66, .12, .46), .11), 104) ADD(box(q - float3(-.66, .14, 0), float3(.09, .38, .42), .06), 104)
    for (int i = 0; i < 3; i++) { float x = i == 0 ? -.34 : (i == 1 ? .30 : .52); float z = .38; ADD(bar_(q, float3(x, -.14, i == 2 ? .22 : z), float3(i == 2 ? .42 : x, .52, i == 2 ? .34 : z), .030, .030), 14) ADD(bar_(q, float3(x, -.14, i == 2 ? -.22 : -z), float3(i == 2 ? .42 : x, .52, i == 2 ? -.34 : -z), .030, .030), 14) }
    ADD(box(q - float3(-.24, -.04, 0), float3(.20, .07, .34), .04), 102) ADD(box(q - float3(-.46, .14, 0), float3(.06, .18, .34), .04), 102)
    ADD(box(turnz(q - float3(.54, .20, 0), .25), float3(.018, .26, .26), .01), 96)
    ADD(length(q - float3(.80, -.12, 0)) - .11, 85) ADD(bar_(q, float3(1.00, -.70, .12), float3(.68, -.08, .08), .040, .040), 86) ADD(bar_(q, float3(1.00, -.70, -.12), float3(.68, -.08, -.08), .040, .040), 86) ADD(bar_(q, float3(.66, .10, -.32), float3(.66, .10, .32), .036, .036), 14) ADD(egg(q - float3(.98, -.45, 0), float3(.22, .08, .13)), 82)
    for (int i = 0; i < 3; i++) { float3 c = i == 0 ? float3(1.00, -.70, 0) : float3(-.46, -.66, i == 1 ? .42 : -.42); ADD(hoop(c - q, .18, .085), 113) ADD(cyl(float3(q.x - c.x, q.z - c.z, q.y - c.y), .10, .06, .02), 86) }
""", ""),
    "multitool": ("""
    float3 q = turny(turnx(p, .18), .16); q.z += .40;
    ADD(box(turnz(q - float3(0, -.40, 0), .05), float3(.82, .34, .22), .30), 72) ADD(box(turnz(q - float3(0, -.40, .23), .05), float3(.56, .060, .014), .03), 86)
    for (int i = 0; i < 2; i++) { ADD(length(q - float3(i == 0 ? -.62 : .62, -.40, .23)) - .085, 13) }
    { float3 s = turnz(q - float3(-.56, -.28, -.08), 2.05); float tip_ = max(box2(float2(s.x - .50, s.y), float2(.48, .21), .03), (s.x - .98) * .62 + s.y * .78); ADD(push(tip_, s.z, .040, .012) * .8, 86) }
    { float3 s = turnz(q - float3(.56, -.28, -.08), 1.05); ADD(box(s - float3(.38, 0, 0), float3(.38, .105, .050), .03), 86) ADD(box(s - float3(.82, 0, 0), float3(.12, .165, .040), .012), 86) }
""", ""),
    "scales": ("""
    float3 q = turny(turnx(p, .16), .18);
    ADD(box(q - float3(0, -.73, 0), float3(.62, .095, .34), .06), 18) ADD(box(q - float3(0, -.89, 0), float3(.82, .045, .46), .02), 11)
    ADD(bar_(q, float3(0, -.54, 0), float3(0, .36, 0), .085, .060), 13)
    ADD(bar_(q, float3(-.70, .36, 0), float3(.70, .36, 0), .045, .045), 13) ADD(length(q - float3(0, .36, .04)) - .10, 13) ADD(bar_(q, float3(0, .36, .10), float3(0, .74, .10), .024, .008), 72) ADD(bar_(q, float3(0, .36, 0), float3(0, .76, 0), .030, .024), 13) ADD(length(q - float3(0, .80, 0)) - .065, 13)
    for (int i = 0; i < 2; i++) { float x = i == 0 ? -.68 : .68; float y = i == 0 ? -.14 : -.02; for (int j = 0; j < 3; j++) { float a = 2.094 * float(j) + .5; ADD(bar_(q, float3(x, .36, 0), float3(x + .26 * sin(a), y, .26 * cos(a)), .011, .011), 86) }
      ADD(max(egg(q - float3(x, y + .02, 0), float3(.32, .17, .32)), q.y - y - .02), 13) }
    ADD(length(q - float3(-.74, -.10, .05)) - .12, 84) ADD(length(q - float3(-.56, -.12, -.06)) - .11, 109) ADD(cyl(q - float3(.68, .07, 0), .12, .10, .02), 111) ADD(length(q - float3(.68, .21, 0)) - .045, 111)
""", ""),
    "vane": ("""
    float3 q = turny(p, .18); q.z += .40;
    ADD(egg(q - float3(0, -.90, 0), float3(.42, .11, .32)), 92) ADD(bar_(q, float3(0, -.90, 0), float3(0, .52, 0), .055, .045), 13)
    ADD(bar_(q, float3(-.54, -.34, 0), float3(.54, -.34, 0), .032, .032), 13) ADD(bar_(q, float3(0, -.34, -.54), float3(0, -.34, .54), .032, .032), 13)
    ADD(length(q - float3(-.58, -.34, 0)) - .085, 13) ADD(length(q - float3(.58, -.34, 0)) - .085, 13) ADD(length(q - float3(0, -.34, .58)) - .085, 72) ADD(length(q - float3(0, -.34, -.58)) - .085, 13) ADD(length(q - float3(0, -.34, 0)) - .11, 13)
    { float3 s = turnz(q - float3(0, .34, .03), -.14); ADD(box(s, float3(.70, .040, .030), .015), 111)
      ADD(push(max((s.x - .98) * .62 + abs(s.y) * .78, .62 - s.x), s.z, .045, .012) * .9, 72)
      float notch = ((-.68 - s.x) * .72 - abs(s.y) * .69); ADD(push(max(box2(float2(s.x + .74, s.y), float2(.28, .28), .01), notch), s.z, .040, .012) * .7, 72) }
    ADD(length(q - float3(0, .62, 0)) - .095, 13)
""", ""),
}
