"""Pocket Office: small true objects of work in black lacquer, graphite, steel, stitched leather, glass and paper, with one electric blue and a little amber.
A thing: (shape, look of its own ids from 40 on). Ids 10 to 25 are the same stuff in every thing."""

STUFF = """
static Look brushed(float3 p, uint c, float r = .26) { float g = noise(float3(p.x * 3, p.y * 170, p.z * 170)) * .6 + noise(float3(p.x * 7 + 4, p.y * 390, p.z * 390)) * .4; return steel(lin(c) * (1 + .14 * g), r + .06 * g); }
static float grain(float3 p) { float3 k = cells(p * 46 + .35 * noise(p * 9)); return smoothstep(.02, .30, k.y - k.x); }
// a flat outline with a bright rim that stands a little proud of it: b the body, r the rim
static float rim(float d2, float z, float w = .032, float h = .03) { return push(abs(d2) - w, z, h, .014); }
// what metal mirrors: a bright room above, a dark line at the height of the eye, a gray floor. gleam: the clear shine over the upper half of lacquer and glass
static float3 room(float3 n, float much) { float y = 2 * n.z * n.y; float up = smoothstep(.10, .75, y), low = smoothstep(-.05, -.60, y); return float3(.93, .96, 1.0) * much * (.10 + .95 * up + .28 * low); }
static float gleam(float3 p, float3 n) { return smoothstep(-.02, .02, p.y - .10 + .10 * p.x * p.x - .05 * p.x) * smoothstep(.80, .93, turned(n).z) * (.45 + .55 * smoothstep(.0, 1.0, p.y)); }
static Look stuff(float id, float3 p, float3 n) { Look m; int k = int(id + .5);
    if (k == 10) { m.col = float3(.013, .014, .018); m.coat = 1; m.coatrough = .05; m.glow = float3(.050, .056, .070) * gleam(p, n); }                  // black lacquer
    else if (k == 11) { m = brushed(p, 0x7A808A, .30); m.glow = room(n, .07); }                                                  // graphite
    else if (k == 12) { m = brushed(p, 0xDEE0E4, .24); m.glow = room(n, .62) * (.72 + .28 * smoothstep(-.9, .9, p.y)) * (1 + .10 * noise(float3(p.x * 3, p.y * 150, p.z * 150))); }                                                  // steel
    else if (k == 13) { m = steel(lin(0xF2F3F5), .07); m.glow = room(n, .72); }                                                  // chrome
    else if (k == 14) { m.col = lin(0x0A55FF); m.coat = 1; m.coatrough = .05; m.glow = lin(0x0A55FF) * .16 + float3(.10, .17, .30) * gleam(p, n); }  // the blue
    else if (k == 15) { m.col = lin(0xFF9408); m.coat = 1; m.coatrough = .06; m.glow = lin(0xFF9408) * .12; }  // amber
    else if (k == 16) { float g = grain(p); m.col = float3(.030, .031, .036) * (.72 + .40 * g); m.coat = .6; m.coatrough = .34; m.rough = .8; }  // leather
    else if (k == 17) { m.col = lin(0xD9DCE2); m.rough = .8; }                                        // thread
    else if (k == 18) { m.col = lin(0xF6F5F1) * (1 + .03 * fbm(p * 30)); m.rough = 1; m.glow = float3(.10); }  // paper
    else if (k == 19) { m.col = float3(.006, .009, .016); m.coat = 1; m.coatrough = .012; m.glow = float3(.004, .010, .026); }  // dark glass
    else if (k == 20) { m.col = lin(0xECEEF2); m.coat = 1; m.coatrough = .07; }                       // white lacquer
    else if (k == 21) { m.col = float3(.028, .029, .033); m.rough = .8; m.coat = .25; m.coatrough = .5; }      // rubber
    else if (k == 22) { m.col = lin(0x2F7BFF) * .3; m.coat = 1; m.coatrough = .02; m.glow = lin(0x2F7BFF) * 1.0; }  // a lit screen
    return m; }
"""

THINGS = {
    # A telephone for the desk: the handset lies at the left, a lit display, twelve keys
    "phone": ("""
    float3 q = p - float3(.10, -.04, 0); float d = box2(q.xy, float2(.80, .82), .13);
    ADD(push(d, q.z, .13, .05), 10) ADD(rim(d + .02, q.z - .10), 13)
    { float3 s = q - float3(.24, .46, .15); float e = box2(s.xy, float2(.43, .20), .04); ADD(push(e, s.z, .03, .012), 22) ADD(rim(e, s.z - .01, .020, .03), 13) }
    { float2 g = float2(q.x - .24, q.y + .24); float2 c = float2(clamp(round(g.x / .30), -1.0, 1.0) * .30, clamp(round((g.y - .125) / .25), -2.0, 1.0) * .25 + .125);
      ADD(push(box2(g - c, float2(.115, .085), .04), q.z - .15, .055, .025), 12) }
    { float3 s = q - float3(-.56, .0, .26); float t = clamp(s.y, -.66, .66); float grip = length(float3(s.x, s.y - t, (s.z - .10 + .16 * s.y * s.y) * 1.1)) - .145;
      float3 c = float3(s.x, abs(s.y) - .70, s.z); float cup = box(c, float3(.225, .20, .15), .11); ADD(smin(grip, cup, .14) * .85, 12)
      ADD(box(s - float3(0, 0, .235), float3(.035, .30, .02), .015), 14) }
""", ""),
    # A speech bubble of black lacquer in a chrome frame, three lines of what was said
    "messages": ("""
    float2 a = p.xy - float2(0, .14); float d = box2(a, float2(.98, .70), .30); d = smin(d, tri2(p.xy, float2(-.62, -.40), float2(-.10, -.45), float2(-.66, -.98)) - .02, .05);
    ADD(push(d, p.z, .17, .07), 10) ADD(rim(d + .025, p.z - .13, .040, .045), 13) ADD(rim(d + .025, p.z + .13, .040, .045), 13)
    ADD(box(p - float3(0, .42, .18), float3(.62, .075, .035), .03), 14) ADD(box(p - float3(0, .14, .18), float3(.62, .075, .035), .03), 14) ADD(box(p - float3(-.20, -.14, .18), float3(.42, .075, .035), .03), 20)
""", ""),
    # An envelope of heavy paper with a blue lining, closed with an amber seal
    "mail": ("""
    float d = box2(p.xy, float2(1.0, .68), .05); ADD(push(d, p.z, .07, .03), 18)
    { float f = tri2(p.xy, float2(-.96, .67), float2(.96, .67), float2(0, -.16)); ADD(push(f - .035, p.z - .095, .012, .008), 14) ADD(push(f + .035, p.z - .120, .020, .012), 18) }
    { float3 s = p - float3(0, -.10, .15); float a = atan2(s.y, s.x); ADD(push(length(s.xy) - .19 - .010 * cos(a * 9), s.z, .045, .03), 15) ADD(hoop(s - float3(0, 0, .04), .125, .016), 15) }
    ADD(box(p - float3(0, -.655, .0), float3(.95, .035, .085), .012), 13)
""", ""),
    # A flat camera for the pocket: steel, a leather grip, a lens with one blue ring
    "camera": ("""
    float3 q = p + float3(0, .05, 0); float d = box2(q.xy, float2(1.0, .62), .14); ADD(push(d, q.z, .22, .06), 12) ADD(rim(d + .01, q.z - .19, .022, .025), 13)
    ADD(push(box2(q.xy - float2(-.76, -.06), float2(.155, .46), .07), q.z - .23, .035, .025), 16)
    { float3 l = q - float3(.17, -.06, .22); float r = length(l.xy); ADD(disc(l, .50, .06, .02), 13) ADD(disc(l - float3(0, 0, .08), .455, .09, .02), 10)
      ADD(max(disc(l - float3(0, 0, .17), .385, .03, .012), -(r - .335)), 14) ADD(max(disc(l - float3(0, 0, .20), .325, .05, .012), -(r - .265)), 13) ADD(egg(l - float3(0, 0, .15), float3(.27, .27, .075)), 40) }
    ADD(push(box2(q.xy - float2(.78, .44), float2(.13, .075), .025), q.z - .225, .025, .012), 20)
    ADD(cyl(q - float3(-.58, .67, 0), .15, .065, .03), 13) ADD(box(q - float3(.05, .64, 0), float3(.20, .04, .09), .02), 10)
""", "if (id > 39) { float3 l = p + float3(-.17, .11, 0); float r = length(l.xy); m.col = float3(.004, .006, .014); m.coat = 1; m.coatrough = .01; m.glow = mix(float3(.01, .05, .20), float3(.10, .03, .20), smoothstep(.05, .25, r)) * .8; }\n"),
    # A picture for the desk in a steel frame with a black mount: a mountain under an amber sun; a blue print leans behind it
    "photos": ("""
    { float3 q = float3(rot(p.xy - float2(.10, -.02), .20), p.z + .09); ADD(push(box2(q.xy, float2(.86, .74), .03), q.z, .022, .008), 14) }
    { float3 q = float3(rot(p.xy - float2(-.04, -.04), -.06), p.z - .02); float d = box2(q.xy, float2(.92, .78), .05); ADD(push(d, q.z, .045, .015), 10) ADD(rim(d + .045, q.z - .04, .055, .045), 12) ADD(push(box2(q.xy, float2(.72, .58), .01), q.z - .050, .010, .004), 40) }
""", """
    if (id > 39) { float2 q = rot(p.xy - float2(-.04, -.04), -.06); m.coat = 1; m.coatrough = .05; m.rough = .8; m.col = mix(lin(0x9CC6FF), lin(0x1E62F5), smoothstep(-.2, .6, q.y)); m.glow = m.col * .12;
      if (length(q - float2(.36, .28)) < .135) m.col = lin(0xFFA51E); float a = .34 - abs(q.x + .20) * .95, b = .06 - abs(q.x - .36) * .80; float s = .06 * sin(q.x * 31) + .03 * sin(q.x * 57);
      if (q.y < b) m.col = lin(0x59606C); if (q.y < a) m.col = q.y > a - .17 + s ? lin(0xF4F6FA) : lin(0x30353E); if (q.y < -.38 + .03 * sin(q.x * 5)) m.col = lin(0x15181E); }
"""),
    # A folded map with a blue road and an amber pin with a steel point
    "maps": ("""
    float3 q = p + float3(0, .20, 0); { float x = clamp(q.x, -.96, .96); float k = abs(fract((x + .96) / .96) - .5) * 2; float z = .16 * k - .06; float s = q.y - .07 * k; ADD(max(max(abs(q.z - z) - .022, abs(q.x) - .96), abs(s) - .62) * .72, 40) }
    { float3 s = p - float3(.24, -.26, .20); ADD(pin(s, .035, .035, .25), 13) float3 g = s - float3(0, .70, 0); ADD(length(g) - .36, 15) ADD(pin(s - float3(0, .08, 0), .03, .20, .42), 15) }
""", """
    if (id < 15.5 && id > 14.5 && dot(normalize(p - float3(.24, .44, .20)), float3(-.375, .267, .888)) > .885) m = stuff(20, p, n);
    if (id > 39) { m = stuff(18, p, n); float2 q = p.xy + float2(0, .20); float w = q.y - .22 * sin(q.x * 2.6 + .5); float v = q.x + .42 + .16 * sin(q.y * 4); m.col = lin(0xEEF0F3);
      if (q.x > .30 && q.y < -.22 + .10 * sin(q.x * 6)) m.col = lin(0xA9CBFF); if (abs(q.x - .62) < .022 || abs(q.y - .40 + .1 * q.x) < .022 || abs(q.y + .42 - .1 * q.x) < .022) m.col = lin(0xB4BAC4); if (abs(v) < .035) m.col = lin(0x5B626E); if (abs(w) < .060) m.col = lin(0x0A55FF); float ed = q.y - .07 * abs(fract((q.x + .96) / .96) - .5) * 2; if (abs(ed) > .575 || abs(q.x) > .915) m.col = lin(0x0A55FF); }
"""),
    # A calendar for the desk: a leather stand, steel rings, one day marked in blue
    "calendar": ("""
    float3 q = p + float3(0, .06, 0); float d = box2(q.xy, float2(.90, .86), .08); ADD(push(d, q.z + .07, .07, .03), 16) ADD(rim(d + .02, q.z - .0, .022, .02), 13)
    float e = box2(q.xy - float2(0, -.03), float2(.78, .74), .03); ADD(push(e, q.z - .03, .045, .010), 18) { float t = max(e, .40 - q.y); ADD(push(t, q.z - .078, .012, .005), 14) }
    { float2 g = q.xy - float2(0, -.19); float2 c = float2(clamp(round(g.x / .29), -2.0, 2.0) * .29, clamp(round(g.y / .27), -1.0, 1.0) * .27); float b = push(box2(g - c, float2(.105, .095), .02), q.z - .080, .014, .006); bool on = c.x > .2 && c.x < .4 && abs(c.y) < .1; ADD(b, on ? 14.0 : 11.0) if (on) ADD(rim(box2(g - c, float2(.135, .125), .03), q.z - .085, .014, .014), 15) }
    { float x = abs(abs(q.x) - .30) - .16; ADD(length(float2(length(float2(q.y - .80, q.z - .0)) - .155, x)) - .032, 13) }
""", ""),
    # A clock in a steel case, a black face, one blue hand
    "clock": ("""
    float r = length(p.xy), a = atan2(p.x, p.y); ADD(disc(p, .97, .15, .06), 12) ADD(hoop(p - float3(0, 0, .13), .885, .085), 13) ADD(disc(p - float3(0, 0, .135), .84, .03, .01), 10)
    { float k = round(a / .5235988) * .5235988; float2 c = rot(p.xy, -k); bool big = abs(sin(2 * k)) < .1; ADD(push(box2(c - float2(0, .685), float2(big ? .034 : .020, big ? .100 : .060), .008), p.z - .172, .016, .006), 20) }
    { float2 c = rot(p.xy, -1.02); ADD(push(box2(c - float2(0, .19), float2(.045, .29), .02), p.z - .20, .018, .008), 13) }
    { float2 c = rot(p.xy, 1.02); ADD(push(box2(c - float2(0, .27), float2(.034, .39), .02), p.z - .235, .018, .008), 13) }
    { float2 c = rot(p.xy, 2.72); ADD(push(box2(c - float2(0, .22), float2(.014, .46), .008), p.z - .27, .014, .006), 14) } ADD(disc(p - float3(0, 0, .27), .072, .035, .015), 14)
""", ""),
    # Headphones: a steel band, leather cushions with a seam, a blue ring on each shell
    "music": ("""
    { float3 q = p - float3(0, .02, 0); float t = clamp(atan2(q.x, q.y), -1.52, 1.52); float2 c = float2(sin(t), cos(t)); float R = .80; float u_ = length(q.xy) - R; float out_ = abs(t) < 1.5 ? 0.0 : 1.0; (void) out_; float e = dot(q.xy, float2(cos(t), -sin(t)));
      ADD(length(max(abs(float3(length(q.xy - c * R) < 1e4 ? dot(q.xy, c) - R : u_, e, q.z)) - float3(.030, .005, .10), 0.0)) - .022, 12)
      float s = clamp(t, -.80, .80); float2 k = float2(sin(s), cos(s)); float f = dot(q.xy, float2(k.y, -k.x)); ADD(length(max(abs(float3(dot(q.xy, k) - .755, f, q.z)) - float3(.025, .005, .11), 0.0)) - .055, 16) }
    { float3 q = float3(abs(p.x) - .80, p.y + .42, p.z); float3 c = float3(q.x, q.y, q.z); ADD(egg(c - float3(-.17, 0, 0), float3(.17, .44, .38)), 16) ADD(push(length(c.yz * float2(.88, 1)) - .355, c.x - .05, .13, .06), 10) ADD(push(abs(length(c.yz * float2(.88, 1)) - .30) - .035, c.x - .175, .022, .010), 14)
      ADD(push(length(c.yz * float2(.88, 1)) - .25, c.x - .175, .018, .010), 12) ADD(rim(length(c.yz * float2(.88, 1)) - .355, c.x + .06, .030, .022), 13) ADD(rod(p * float3(sign(p.x), 1, 1), float3(.80, .06, 0), float3(.80, -.16, 0), .05), 13) }
""", ""),
    # A cloud of white lacquer before an amber sun in a steel ring, three blue drops
    "weather": ("""
    { float3 q = p - float3(.36, .42, -.22); ADD(disc(q, .47, .09, .05), 15) ADD(hoop(q - float3(0, 0, .03), .485, .050), 13) }
    { float3 q = p - float3(-.06, -.08, .06); ADD(puffs(q * 1.0), 20) }
    { float x = clamp(round((p.x + .06) / .48), -1.0, 1.0) * .48 - .06; float3 q = p - float3(x, -.86 + .06 * abs(x), .06); ADD(pin(q, .105, .015, .24), 14) }
""", ""),
    # A wheel of steel with ten teeth, a black ring and a blue hub
    "settings": ("""
    float r = length(p.xy), a = atan2(p.y, p.x), s = 6.2831853 / 10; float k = round(a / s) * s; float2 c = rot(p.xy, k); float wide = .150 - .11 * (c.x - .80);
    float d = smin(r - .76, box2(c - float2(.80, 0), float2(.19, wide), .04), .05); d = max(d, -(r - .30)); ADD(push(d, p.z, .17, .035) * .9, 12)
    ADD(max(push(r - .60, p.z - .17, .035, .012), -(r - .44)), 10) ADD(rim(r - .62, p.z - .175, .022, .022), 13) ADD(max(disc(p, .42, .22, .04), -(r - .27)), 13) ADD(disc(p, .28, .17, .03), 14)
""", ""),
    # A carrier bag of black lacquered paper with a blue band and steel eyelets
    "store": ("""
    float3 q = p + float3(0, .22, 0); float wide = .74 + .05 * q.y; float d = box2(q.xy, float2(wide, .72), .03); ADD(push(d, q.z, .25, .02) * .95, 10) ADD(rim(d + .01, q.z - .24, .016, .018), 13)
    ADD(box(q - float3(0, -.12, 0), float3(.755, .17, .262), .012), 14)
    { float3 h_ = float3(q.x, q.y - .72, abs(q.z) - .19); float b = length(float2(length(float2(h_.x, max(h_.y - .10, 0.0))) - .33, h_.z)) - .040; b = max(b, -h_.y - .22); ADD(b, 12) float3 e = float3(abs(q.x) - .33, q.y - .53, abs(q.z) - .25); ADD(length(float2(length(e.xy) - .062, e.z)) - .024, 13) }
""", ""),
    # A heart of blue glass in a chrome frame, the pulse runs across it
    "health": ("""
    float2 a = (p.xy + float2(0, .90)) / 1.62; float d = heart2(a) * 1.62; ADD(push(d + .02, p.z, .17, .12), 14) ADD(rim(d + .015, p.z - .06, .045, .055), 13)
    { float3 s = float3(p.x, p.y - .12, p.z - .165); float l = 1e9; float2 v[7] = { float2(-.74, 0), float2(-.34, 0), float2(-.20, .24), float2(-.02, -.36), float2(.16, .30), float2(.28, 0), float2(.74, 0) };
      for (int i = 0; i < 6; i++) l = min(l, rod(s, float3(v[i], 0), float3(v[i + 1], 0), .042)); ADD(l, 20) }
""", ""),
    # A plate with a blue ring between a steel fork and a steel knife
    "food": ("""
    float r = length(p.xy); ADD(disc(p, .66, .045, .03), 20) ADD(hoop(p - float3(0, 0, .045), .62, .045), 20) ADD(max(push(r - .50, p.z - .045, .012, .005), -(r - .44)), 14) ADD(rim(r - .665, p.z, .014, .02), 13)
    { float3 f = p - float3(-.84, 0, .10); float t = box2(f.xy - float2(0, .46), float2(.155, .24), .05); float g = abs(abs(f.x) - .052); (void) g; float x = f.x - clamp(round(f.x / .098), -1.0, 1.0) * .098; float gap = box2(float2(abs(x) - .049, f.y - .62), float2(.019, .25)); t = max(t, -gap); t = min(t, box2(f.xy - float2(0, -.32), float2(.052, .56), .045)); ADD(push(t, f.z, .035, .018), 12) ADD(box(f - float3(0, -.55, 0), float3(.075, .33, .055), .05), 10) }
    { float3 f = p - float3(.84, 0, .10); float t = both(box2(f.xy - float2(0, .38), float2(.115, .52), .02), length(f.xy - float2(-.52, .28)) - .68, .02); ADD(push(t, f.z, .030, .016), 12) ADD(box(f - float3(0, -.52, 0), float3(.080, .36, .055), .05), 10) }
""", ""),
    # The model of a house: white walls, a roof of black lacquer with a steel edge, a blue door and light in the window
    "home": ("""
    float3 q = p + float3(0, .10, 0); ADD(box(q - float3(0, -.34, 0), float3(.68, .46, .40), .02), 20) ADD(push(tri2(q.xy, float2(-.68, .10), float2(.68, .10), float2(0, .74)), q.z, .40, .01), 20)
    { float2 a = float2(abs(q.x), q.y - .93); float2 c = rot(a, -.755); float s = box2(c - float2(.58, 0), float2(.66, .065), .02); s = max(s, -abs(q.x) + 0.0 * q.y - .02); ADD(push(s, q.z, .52, .02), 14) ADD(push(box2(c - float2(.58, 0), float2(.665, .072), .02), q.z - .525, .022, .010), 13) }
    ADD(box(q - float3(.42, .72, -.12), float3(.10, .26, .10), .015), 12)
    ADD(box(q - float3(-.24, -.46, .40), float3(.18, .33, .035), .012), 10) ADD(length(q - float3(-.12, -.46, .455)) - .030, 13) ADD(box(q - float3(.29, -.32, .40), float3(.20, .19, .022), .01), 40) ADD(rim(box2(q.xy - float2(.29, -.32), float2(.205, .195), .01), q.z - .42, .024, .024), 13)
    ADD(box(q - float3(0, -.83, 0), float3(.84, .045, .54), .02), 12)
""", "if (id > 39) { m.col = lin(0xFFB030); m.coat = 1; m.coatrough = .04; m.glow = lin(0xFFA020) * 1.3; }\n"),
    # A paw of stitched leather, each pad in a steel frame
    "pets": ("""
    float2 a = float2(abs(p.x), p.y); float m_ = smin(length((p.xy - float2(0, -.30)) * float2(.95, 1.15)) - .40, length((a - float2(.30, -.56)) * float2(1, 1.1)) - .25, .20);
    float i = length((rot(a - float2(.27, .60), .10)) * float2(1.28, .90)) - .235, o = length((rot(a - float2(.72, .16), .42)) * float2(1.28, .92)) - .215; float d = min(m_, min(i, o));
    ADD(push(d + .02, p.z, .17, .13) * .9, 16) ADD(rim(d, p.z - .02, .042, .085) * .9, 13)
    { float turn = atan2(p.y + .40, p.x); if (d == m_ && p.y > -.36) ADD(max(length(float2(d + .125, p.z - .165)) - .020, -sin(turn * 26)) * .6, 17) }
    { float2 h2 = (p.xy - float2(0, -.55)) / .34; ADD(push(heart2(h2) * .34, p.z - .17, .035, .02), 14) }
""", ""),
}
