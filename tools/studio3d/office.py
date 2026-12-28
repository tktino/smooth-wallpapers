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
    else if (k == 16) { float g = grain(p); m.col = float3(.018, .019, .023) * (.72 + .40 * g); m.coat = .42; m.coatrough = .34; m.rough = .8; }  // leather
    else if (k == 17) { m.col = lin(0xD9DCE2); m.rough = .8; }                                        // thread
    else if (k == 18) { m.col = lin(0xF6F5F1) * (1 + .03 * fbm(p * 30)); m.rough = 1; m.glow = float3(.10); }  // paper
    else if (k == 19) { m.col = float3(.006, .009, .016); m.coat = 1; m.coatrough = .012; m.glow = float3(.004, .010, .026); }  // dark glass
    else if (k == 20) { m.col = lin(0xECEEF2); m.coat = 1; m.coatrough = .07; }                       // white lacquer
    else if (k == 21) { m.col = float3(.028, .029, .033); m.rough = .8; m.coat = .25; m.coatrough = .5; }      // rubber
    else if (k == 22) { m.col = lin(0x2F7BFF) * .3; m.coat = 1; m.coatrough = .02; m.glow = lin(0x2F7BFF) * 1.0; }  // a lit screen
    if (k == 10 || k == 16) m.coat *= mix(1.0, .22, smoothstep(.25, .85, n.y));      // black stays black where it looks up into the light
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
    # A clapperboard: black lacquer, a striped bar, a blue sign to play
    "video": ("""
    { float d = box2(p.xy - float2(0, -.24), float2(.94, .58), .08); ADD(push(d, p.z, .10, .03), 10) ADD(rim(d + .02, p.z - .08), 13) ADD(push(tri2(p.xy, float2(-.20, .06), float2(-.20, -.54), float2(.34, -.24)) - .04, p.z - .12, .045, .025), 14) }
    { float3 q = float3(rot(p.xy - float2(-.90, .42), .20), p.z); ADD(push(box2(q.xy - float2(.92, .13), float2(.95, .125), .03), q.z, .10, .025), 40) } ADD(disc(p - float3(-.80, .42, .10), .07, .035, .015), 13)
""", "if (id > 39) { float2 q = rot(p.xy - float2(-.90, .42), .20); bool k = fract((q.x + q.y * .8) / .42) < .5; m = stuff(k ? 20 : 10, p, n); }\n"),
    # A globe of blue glass with steel lines on a stand
    "browser": ("""
    float3 q = p - float3(0, .14, 0); float r = length(q); ADD(r - .70, 14) float3 g = float3(rot(q.xy, .35), q.z);
    for (int i = 0; i < 3; i++) { float2 a = rot(g.xz, i * 1.0472); ADD(length(float2(length(float2(a.x, g.y)) - .705, a.y)) - .020, 12) } for (int i = -1; i < 2; i++) ADD(length(float2(length(g.xz) - sqrt(.497 - .1296 * i * i), g.y - .36 * i)) - .020, 12)
    { float t = clamp(atan2(q.x, -q.y), -.9, 1.9); float2 c = float2(sin(t), -cos(t)) * .85; ADD(length(float3(q.xy - c, q.z)) - .050, 13) } ADD(rod(p, float3(0, -.72, 0), float3(0, -.92, 0), .06), 13) ADD(cyl(p + float3(0, .95, 0), .44, .055, .03), 10) ADD(cyl(p + float3(0, .90, 0), .30, .03, .02), 13)
""", ""),
    # A folder of blue card with papers in it
    "files": ("""
    { float d = min(box2(p.xy - float2(0, -.02), float2(.96, .66), .08), box2(p.xy - float2(-.50, .60), float2(.42, .20), .09)); ADD(push(d, p.z + .13, .035, .015), 10) ADD(rim(d + .012, p.z + .11, .018, .02), 13) }
    ADD(box(p - float3(.04, .10, -.03), float3(.82, .62, .035), .012), 18) ADD(box(p - float3(-.02, .02, .06), float3(.84, .60, .025), .012), 18)
    { float3 q = float3(p.x, p.y + .72, p.z - .13); q = float3(q.x, rot(q.yz, -.10)); float d = box2(q.xy - float2(0, .56), float2(.98, .56), .09); ADD(push(d, q.z, .045, .02), 14) ADD(push(box2(q.xy - float2(-.50, .70), float2(.30, .13), .03), q.z - .055, .015, .008), 20) }
""", ""),
    # A pad on a steel spiral, written lines, an amber pencil
    "notes": ("""
    float3 q = p + float3(.08, .06, 0); float d = box2(q.xy, float2(.76, .88), .06); ADD(push(d, q.z + .05, .07, .02), 10) ADD(push(d + .115, q.z - .04, .035, .01), 18)
    { float x = clamp(round(q.x / .25), -2.0, 2.0) * .25; ADD(length(float2(length(float2(q.y - .84, q.z - .02)) - .13, q.x - x)) - .028, 13) }
    for (int i = 0; i < 4; i++) ADD(push(box2(q.xy - float2(i == 3 ? -.20 : 0, .46 - .27 * i), float2(i == 3 ? .34 : .54, .036), .03), q.z - .078, .010, .004), i == 0 ? 14.0 : 11.0)
    { float3 s = float3(rot(p.xy - float2(.56, -.28), -.62), p.z - .22); float a = s.y; ADD(push(box2(s.xy - float2(0, .14), float2(.095, .60), .03), s.z, .09, .04), 15) ADD(cyl(s - float3(0, .80, 0), .098, .07, .02), 13) ADD(cyl(s - float3(0, .90, 0), .095, .06, .04), 14)
      ADD(max(length(s.xz) - .10 * clamp((a + .74) / .28, 0.0, 1.0), max(a + .46, -.74 - a)) * .85, a < -.64 ? 10.0 : 18.0) }
""", ""),
    # A calculator: a lit display, steel keys, one amber and one blue
    "calculator": ("""
    float d = box2(p.xy, float2(.74, .98), .12); ADD(push(d, p.z, .12, .05), 10) ADD(rim(d + .02, p.z - .09), 13) { float e = box2(p.xy - float2(0, .60), float2(.56, .20), .04); ADD(push(e, p.z - .12, .02, .01), 22) ADD(rim(e, p.z - .125, .020, .022), 13) }
    { float2 g = p.xy - float2(0, -.32); float2 c = float2(clamp(round((g.x - .15) / .30), -2.0, 1.0) * .30 + .15, clamp(round((g.y - .14) / .28), -2.0, 1.0) * .28 + .14); ADD(push(box2(g - c, float2(.115, .100), .035), p.z - .14, .05, .025), c.x > .4 ? (c.y < -.3 ? 15.0 : 14.0) : 12.0) }
""", ""),
    # A game controller of black lacquer with two steel sticks
    "games": ("""
    float2 a = float2(abs(p.x), p.y); float d = smin(box2(p.xy - float2(0, .16), float2(.66, .34), .30), length((rot(a - float2(.70, -.12), .38)) * float2(1, .62)) - .30, .22); ADD(push(d, p.z, .17, .11), 10) ADD(rim(d, p.z - .02, .030, .05), 13)
    for (int i = -1; i < 2; i += 2) { float3 s = p - float3(.27 * i, -.10, .17); ADD(disc(s, .165, .03, .015), 13) ADD(disc(s - float3(0, 0, .06), .125, .05, .03), 21) }
    { float3 s = p - float3(-.58, .24, .18); ADD(min(push(box2(s.xy, float2(.165, .055), .02), s.z, .035, .015), push(box2(s.xy, float2(.055, .165), .02), s.z, .035, .015)), 12) }
    { float2 s = p.xy - float2(.58, .24); float2 c = abs(s.x) > abs(s.y) ? float2(sign(s.x) * .125, 0) : float2(0, sign(s.y) * .125); ADD(egg(float3(s - c, p.z - .18), float3(.068, .068, .05)), s.y > abs(s.x) ? 15.0 : 14.0) } ADD(push(box2(p.xy - float2(0, .30), float2(.10, .035), .03), p.z - .175, .02, .01), 22)
""", ""),
    # An address book in black leather with blue tabs and a steel portrait
    "contacts": ("""
    float d = box2(p.xy - float2(-.06, 0), float2(.76, .96), .10); ADD(push(d + .05, p.z + .02, .11, .01), 18) ADD(push(d, p.z - .10, .035, .02), 16) ADD(push(d, p.z + .14, .035, .02), 16) ADD(box(p - float3(-.78, 0, -.02), float3(.06, .94, .155), .05), 16) ADD(rim(d + .015, p.z - .125, .016, .018), 13)
    for (int i = 0; i < 3; i++) ADD(box(p - float3(.74, .52 - .46 * i, -.02), float3(.14, .16, .035), .03), i == 1 ? 15.0 : 14.0)
    { float3 s = p - float3(.0, .02, .14); ADD(egg(s - float3(0, .27, 0), float3(.215, .235, .075)), 12) float b = push(both(length((s.xy - float2(0, -.44)) * float2(.82, 1)) - .36, -s.y - .42, .06), s.z, .055, .03); ADD(b, 12) }
""", ""),
    # A wallet of stitched leather with a blue card and a note in it
    "wallet": ("""
    ADD(box(float3(rot(p.xy - float2(-.12, .34), -.07), p.z + .06), float3(.68, .36, .018), .012), 14) ADD(box(float3(rot(p.xy - float2(.10, .28), .05), p.z + .01), float3(.72, .32, .018), .012), 12)
    float d = box2(p.xy - float2(0, -.16), float2(.97, .62), .13); ADD(push(d, p.z + .10, .05, .03), 16) ADD(push(max(d, p.y - .34), p.z - .08, .09, .06), 16) ADD(rim(d, p.z + .10, .014, .02), 13)
    { float t = abs(p.x) > .80 ? p.y : p.x; float line = abs(max(d, p.y - .34) + .075); ADD(max(length(float2(line, p.z - .168)) - .016, .035 - abs(fract(t / .11) - .5) * .11) * .7, 17) }
    { float3 s = p - float3(.78, -.14, .17); ADD(push(box2(s.xy, float2(.27, .15), .14), s.z, .045, .025), 16) ADD(egg(s - float3(-.10, 0, .05), float3(.085, .085, .05)), 13) }
""", ""),
    # A bank: four steel columns under a white gable with a blue disc
    "bank": ("""
    ADD(push(tri2(p.xy, float2(-.90, .40), float2(.90, .40), float2(0, .90)) - .05, p.z, .30, .03), 20) ADD(push(tri2(p.xy, float2(-.90, .40), float2(.90, .40), float2(0, .90)) - .02, p.z - .30, .02, .01), 12) ADD(disc(p - float3(0, .57, .31), .145, .035, .02), 14)
    ADD(box(p - float3(0, .30, 0), float3(.94, .075, .32), .02), 10) { float x = clamp(round((p.x + .24) / .48), -1.0, 2.0) * .48 - .24; float3 c = float3(p.x - x, p.y + .20, p.z - .12); ADD(cyl(c, .115 - .010 * cos(atan2(c.z, c.x) * 12), .44, .01) * .9, 13) ADD(box(c - float3(0, .40, 0), float3(.155, .045, .15), .02), 12) ADD(box(c + float3(0, .40, 0), float3(.155, .045, .15), .02), 12) }
    ADD(box(p - float3(0, -.20, -.16), float3(.80, .44, .06), .01), 14) ADD(box(p + float3(0, .72, 0), float3(.94, .070, .34), .02), 12) ADD(box(p + float3(0, .87, 0), float3(1.03, .070, .42), .02), 10)
""", ""),
    # A cart of steel wire with a blue parcel in it
    "shopping": ("""
    { float2 a = p.xy; float d = max(max(a.y - .34, -.30 - a.y), max(-(a.x + .56 + .20 * (a.y - .34)), a.x - .84 - .26 * (a.y - .34))) ; float shell = max(d, abs(p.z) - .30); float gx = abs(fract((a.x - .02 * a.y) / .19) - .5) * .19 - .070, gy = abs(fract((a.y - .02) / .19) - .5) * .19 - .070; float hole = max(gx, gy); (void) hole;
      float x = clamp(round(a.x / .20), -2.0, 3.0) * .20, y = clamp(round((a.y - .02) / .21), -1.0, 1.0) * .21 + .02; float wire = min(length(float2(a.x - x - .06 * (a.y - .02) * (x + .2), abs(p.z) - .28)) - .022, length(float2(a.y - y, abs(p.z) - .28)) - .022); ADD(max(wire, d - .01) * .8, 12)
      ADD(max(abs(d) - .032, abs(abs(p.z) - .28) - .035) * .8, 13) (void) shell; }
    ADD(box(p - float3(.02, .22, 0), float3(.30, .40, .21), .02), 14) ADD(box(p - float3(.02, .22, 0), float3(.055, .405, .215), .01), 20) ADD(box(p - float3(.50, .14, 0), float3(.16, .28, .20), .02), 15)
    { float3 s = float3(p.xy, abs(p.z) - .28); ADD(rod(s, float3(-.58, .34, 0), float3(-.74, .74, 0), .042), 13) ADD(rod(s, float3(-.44, -.30, 0), float3(-.52, -.56, 0), .036), 13) ADD(rod(s, float3(-.52, -.56, 0), float3(.72, -.56, 0), .036), 13) float x = p.x > .1 ? .56 : -.36; float3 w_ = s - float3(x, -.76, 0); ADD(disc(w_, .150, .055, .03), 21) ADD(disc(w_, .075, .065, .02), 13) } ADD(rod(p, float3(-.76, .76, -.32), float3(-.76, .76, .32), .062), 10)
""", ""),
    # A small aeroplane of white lacquer with blue wings
    "flights": ("""
    float3 q = float3(rot(p.xy, -.62), p.z); float2 a = float2(abs(q.x), q.y); float body = length(float3(q.x, max(abs(q.y - .02) - .62, 0.0) * .55, q.z)) - .165; ADD(body * .9, 20)
    { float2 c = a - float2(0, .20); float w = max(max(c.y + .62 * c.x, -(c.y + .36 + .42 * c.x)), c.x - 1.02); ADD(push(w * .85, q.z + .03, .045, .025), 14) } { float2 c = a - float2(0, -.56); float w = max(max(c.y + .62 * c.x, -(c.y + .20 + .36 * c.x)), c.x - .42); ADD(push(w * .85, q.z + .01, .035, .02), 14) }
    { float2 c = float2(q.y + .52, q.z); float w = max(max(c.x + .55 * c.y, -(c.x + .28 + .25 * c.y)), max(c.y - .46, -c.y)); ADD(push(w * .85, q.x, .032, .02), 12) } for (int i = -1; i < 2; i += 2) ADD(length(float3(q.x - .42 * i, max(abs(q.y - .02) - .11, 0.0), q.z + .10)) - .095, 13) ADD(max(egg(q - float3(0, .60, .03), float3(.150, .20, .165)), abs(q.y - .66) - .055), 19)
""", ""),
    # A car seen from the front, blue, with a steel grille
    "car": ("""
    for (int i = -1; i < 2; i += 2) ADD(box(p - float3(.66 * i, -.68, .0), float3(.165, .23, .30), .07), 21)
    { float2 a = float2(abs(p.x), p.y); float cab = max(a.y - .80, a.x - .72 + .36 * (a.y - .10)); cab = max(cab, -a.y); ADD(push(cab * .92 - .02, p.z + .10, .34, .08), 14) float g = max(a.y - .70, a.x - .60 + .36 * (a.y - .10)); g = max(g, .16 - a.y); ADD(push(g * .92 - .01, p.z - .245, .02, .01), 19) }
    { float d = box2(p.xy - float2(0, -.24), float2(.96, .38), .20); ADD(push(d, p.z, .46, .12), 14) } { float3 s = float3(abs(p.x) - .66, p.y + .12, p.z - .45); ADD(disc(s, .165, .035, .02), 13) ADD(egg(s - float3(0, 0, .03), float3(.125, .125, .06)), 20) }
    { float d = box2(p.xy - float2(0, -.16), float2(.36, .13), .05); ADD(max(push(d, p.z - .46, .025, .01), .012 - abs(fract(p.y / .075) - .5) * .075), 13) ADD(rim(d, p.z - .46, .018, .03), 13) } ADD(box(p - float3(0, -.52, .46), float3(.84, .062, .05), .04), 12) ADD(box(p - float3(0, -.40, .47), float3(.19, .055, .03), .015), 20) ADD(box(float3(abs(p.x) - .98, p.y - .20, p.z - .10), float3(.10, .065, .06), .04), 10)
""", ""),
    # A train of steel seen from the front, a blue band and two amber lamps
    "train": ("""
    float2 a = p.xy - float2(0, .10); float d = box2(a, float2(.66, .82), .30); ADD(push(d, p.z, .40, .10), 12) ADD(push(box2(a - float2(0, .30), float2(.50, .28), .12), p.z - .40, .025, .012), 19) ADD(rim(box2(a - float2(0, .30), float2(.50, .28), .12), p.z - .40, .024, .03), 13)
    ADD(max(push(d - .012, p.z, .425, .10), abs(a.y + .22) - .085), 14) ADD(push(box2(a - float2(0, .69), float2(.24, .055), .03), p.z - .40, .02, .01), 22)
    { float3 s = float3(abs(p.x) - .42, a.y + .50, p.z - .40); ADD(disc(s, .125, .03, .015), 13) ADD(egg(s - float3(0, 0, .02), float3(.090, .090, .05)), 15) } ADD(box(p - float3(0, -.80, .10), float3(.52, .09, .32), .03), 10)
    { float2 r_ = float2(abs(p.x) - (.42 - .22 * (p.y + 1.0)), p.y + .97); ADD(box(float3(abs(p.x) - .46, p.y + .96, p.z - .20), float3(.05, .04, .50), .015), 13) (void) r_; } for (int i = 0; i < 3; i++) ADD(box(p - float3(0, -1.02, .60 - .32 * i), float3(.76, .035, .075), .015), 12)
""", ""),
    # A trolley case of ribbed steel with a blue label
    "travel": ("""
    float3 q = p + float3(0, .20, 0); float d = box2(q.xy, float2(.66, .72), .16); float rib = .016 * smoothstep(-.4, .4, cos(q.x * 6.2832 / .165)) * smoothstep(-.02, -.13, d); ADD(push(d, q.z, .27 + rib, .08) * .75, 12) ADD(max(push(d - .02, q.z, .285, .08), abs(q.z) - .03), 10)
    ADD(rod(float3(abs(q.x), q.yz), float3(.30, .60, -.10), float3(.30, 1.12, -.10), .036), 13) ADD(rod(q, float3(-.30, 1.14, -.10), float3(.30, 1.14, -.10), .066), 10) { float b = box2(q.xy - float2(0, .74), float2(.20, .09), .06); ADD(push(abs(b) - .028, q.z - .06, .04, .02), 10) }
    ADD(egg(float3(abs(q.x) - .46, q.y + .78, q.z - .06), float3(.12, .12, .10)), 21) ADD(push(box2(q.xy - float2(.25, .30), float2(.17, .24), .04), q.z - .295, .025, .012), 14) ADD(push(box2(q.xy - float2(.25, .34), float2(.10, .025), .01), q.z - .325, .01, .004), 20) ADD(push(box2(q.xy - float2(.25, .24), float2(.10, .025), .01), q.z - .325, .01, .004), 20)
    for (int i = -1; i < 2; i += 2) for (int j = -1; j < 2; j += 2) ADD(egg(q - float3(.55 * i, .61 * j, .22), float3(.13, .13, .10)), 10)
""", ""),
    # A dumbbell: black plates with a blue ring on a chrome bar
    "fitness": ("""
    float3 q = float3(rot(p.xy, -.42), p.z); ADD(length(float3(max(abs(q.x) - 1.0, 0.0), q.yz)) - .080, 13) { float r = length(q.yz); float x = abs(q.x); ADD(push(r - .56, x - .52, .105, .04), 10) ADD(push(r - .42, x - .755, .085, .035), 10) ADD(push(abs(r - .30) - .045, x - .845, .012, .006), 14) ADD(push(r - .19, x - .86, .05, .02), 13)
      ADD(push(abs(r - .56) - .018, x - .52, .06, .012), 13) ADD(push(abs(r - .42) - .015, x - .755, .045, .012), 13) } ADD(max(length(q.yz) - .098 - .006 * cos(q.x * 90), abs(q.x) - .30) * .7, 11)
""", ""),
    # A newspaper folded once, with a blue picture
    "news": ("""
    { float3 q = p - float3(.10, .05, -.10); ADD(box(q, float3(.86, .84, .05), .03), 12) } float3 q = p - float3(-.06, -.04, .02); ADD(box(q, float3(.86, .86, .065), .03), 18) ADD(box(q - float3(0, .60, .068), float3(.72, .125, .010), .006), 10)
    ADD(box(q - float3(-.36, .05, .070), float3(.36, .29, .012), .006), 14) ADD(egg(q - float3(-.20, .17, .082), float3(.075, .075, .02)), 15) for (int i = 0; i < 4; i++) ADD(box(q - float3(.40, .29 - .16 * i, .068), float3(.31, .035, .010), .006), 11) for (int i = 0; i < 3; i++) ADD(box(q - float3(i == 2 ? -.16 : 0, -.40 - .15 * i, .068), float3(i == 2 ? .55 : .71, .035, .010), .006), 11)
""", ""),
    # Three books against a steel stop: black, blue, and an amber one that leans
    "books": ("""
    { float3 q = p - float3(-.66, -.02, 0); ADD(box(q, float3(.20, .84, .36), .05), 16) ADD(box(q - float3(0, .56, 0), float3(.206, .045, .366), .03), 13) ADD(box(q - float3(0, -.56, 0), float3(.206, .045, .366), .03), 13) ADD(box(q - float3(0, .08, .35), float3(.095, .26, .02), .01), 12) }
    { float3 q = p - float3(-.22, -.12, 0); ADD(box(q, float3(.215, .74, .36), .05), 14) ADD(box(q - float3(0, .44, 0), float3(.221, .075, .366), .03), 20) ADD(box(q - float3(0, -.52, 0), float3(.221, .030, .366), .03), 20) }
    { float3 q = float3(rot(p.xy - float2(.36, -.10), .27), p.z); ADD(box(q, float3(.185, .78, .34), .05), 15) ADD(box(q - float3(0, .50, 0), float3(.191, .035, .346), .03), 10) ADD(box(q - float3(0, .38, 0), float3(.191, .035, .346), .03), 10) } ADD(box(p - float3(.0, -.92, 0), float3(1.0, .055, .46), .02), 12)
""", ""),
    # A dictation machine: steel, a woven grille, one amber button
    "recorder": ("""
    float d = box2(p.xy, float2(.50, 1.0), .14); ADD(push(d, p.z, .16, .05), 12) ADD(rim(d + .015, p.z - .13, .022, .03), 13) { float2 g = p.xy - float2(0, .62); float e = box2(g, float2(.36, .24), .08); float2 c = g - round(g / .085) * .085; ADD(max(push(e, p.z - .155, .02, .01), .026 - length(c)) * .8, 10) ADD(push(e, p.z - .145, .012, .005), 11) }
    { float e = box2(p.xy - float2(0, .12), float2(.36, .165), .04); ADD(push(e, p.z - .16, .018, .008), 22) ADD(rim(e, p.z - .16, .016, .022), 10) for (int i = -4; i < 5; i++) ADD(push(box2(p.xy - float2(.07 * i, .12), float2(.016, .035 + .065 * abs(sin(i * 1.9 + 1.0))), .012), p.z - .182, .008, .004), 20) }
    { float3 s = p - float3(0, -.44, .16); ADD(disc(s, .235, .03, .015), 13) ADD(disc(s - float3(0, 0, .03), .175, .045, .025), 15) } for (int i = -1; i < 2; i++) ADD(push(box2(p.xy - float2(.24 * i, -.82), float2(.085, .055), .025), p.z - .165, .03, .012), 10)
""", ""),
    # A studio microphone in a steel fork, a blue ring round it
    "podcasts": ("""
    float3 q = p - float3(0, .30, 0); float h_ = length(float3(q.x, q.y - clamp(q.y, -.26, .26), q.z)) - .36; float g = max(abs(sin(atan2(q.x, q.z) * 13)), abs(sin(q.y * 26))); ADD((h_ + .012 * smoothstep(.95, .6, g)) * .6, q.y > -.10 ? 13.0 : 10.0) ADD(cyl(q + float3(0, .10, 0), .385, .055, .03), 14)
    { float2 a = float2(abs(q.x), q.y); float t = a.y > -.05 ? length(float2(a.x - .56, max(a.y - .10, 0.0))) : abs(length(a - float2(0, -.05)) - .56); ADD(length(float2(t, q.z)) - .050, 12) } ADD(rod(p, float3(0, -.32, 0), float3(0, -.82, 0), .055), 13) ADD(cyl(p + float3(0, .90, 0), .46, .06, .035), 10) ADD(cyl(p + float3(0, .835, 0), .24, .03, .02), 13) ADD(egg(float3(abs(q.x) - .56, q.y - .10, q.z), float3(.09, .09, .09)), 10)
""", ""),
    # A table radio of black lacquer with a steel grille and a lit scale
    "radio": ("""
    float3 q = p + float3(0, .18, 0); float d = box2(q.xy, float2(1.0, .62), .16); ADD(push(d, q.z - .06, .21, .06), 10) ADD(rim(d + .02, q.z - .24), 13) ADD(rod(p, float3(.66, .40, -.12), float3(.24, 1.0, -.12), .036), 12) ADD(egg(p - float3(.22, 1.02, -.12), float3(.055, .055, .055)), 14)
    { float2 g = q.xy - float2(-.44, -.02); float r = length(g); float2 c = g - round(g / .095) * .095; ADD(max(push(r - .40, q.z - .275, .022, .01), .028 - length(c)) * .8, 12) ADD(push(r - .40, q.z - .262, .010, .004), 10) ADD(rim(r - .41, q.z - .275, .026, .03), 13) }
    { float e = box2(q.xy - float2(.46, .24), float2(.38, .16), .04); ADD(push(e, q.z - .27, .016, .008), 22) ADD(rim(e, q.z - .272, .018, .022), 13) ADD(push(box2(q.xy - float2(.56, .24), float2(.016, .13), .008), q.z - .292, .010, .004), 15) } for (int i = 0; i < 2; i++) { float3 s = q - float3(.26 + .42 * i, -.26, .29); ADD(disc(s, .135 + .006 * cos(atan2(s.y, s.x) * 20), .06, .02) * .85, 13) ADD(push(box2(s.xy - float2(0, .075), float2(.014, .04), .006), s.z - .062, .008, .004), 14) }
""", ""),
    # A flat television on a steel foot, a mountain on it
    "tv": ("""
    float2 a = p.xy - float2(0, .14); float d = box2(a, float2(1.04, .66), .05); ADD(push(d, p.z, .055, .02), 10) ADD(rim(d + .012, p.z - .045, .016, .02), 13) ADD(push(d + .07, p.z - .055, .010, .004), 40) ADD(box(p - float3(0, -.64, -.03), float3(.10, .18, .04), .02), 12) ADD(egg(p - float3(0, -.84, .02), float3(.50, .055, .24)), 13)
""", """if (id > 39) { float2 q = p.xy - float2(0, .14); m.coat = 1; m.coatrough = .02; m.col = mix(lin(0x58A6FF), lin(0x0A3FD0), smoothstep(-.3, .6, q.y)); float a = .20 - abs(q.x + .30) * .72, b = -.02 - abs(q.x - .46) * .55; if (length(q - float2(.52, .28)) < .115) m.col = lin(0xFFA51E); if (q.y < b) m.col = lin(0x2A62D8); if (q.y < a) m.col = lin(0x12245A); if (q.y < a && q.y > a - .15 + .05 * sin(q.x * 30)) m.col = lin(0xEAF2FF); if (q.y < -.38 + .05 * sin(q.x * 4)) m.col = lin(0x0B1636); m.glow = m.col * .75; }
"""),
    # Two bubbles: a letter in steel, a sign in white
    "translate": ("""
    { float2 a = p.xy - float2(-.34, .34); float d = box2(a, float2(.62, .54), .16); d = min(d, tri2(p.xy, float2(-.74, -.12), float2(-.34, -.16), float2(-.76, -.52)) - .02); ADD(push(d, p.z + .06, .10, .04), 10) ADD(rim(d + .02, p.z - .02, .028, .03), 13)
      float3 s = p - float3(-.36, .34, .05); float l = min(min(rod(s, float3(-.27, -.31, 0), float3(0, .33, 0), .050), rod(s, float3(.27, -.31, 0), float3(0, .33, 0), .050)), rod(s, float3(-.16, -.09, 0), float3(.16, -.09, 0), .045)); ADD(l, 13) }
    { float2 a = p.xy - float2(.38, -.34); float d = box2(a, float2(.60, .54), .16); d = min(d, tri2(p.xy, float2(.36, -.82), float2(.76, -.80), float2(.80, -1.06)) - .02); ADD(push(d, p.z - .14, .10, .04), 14) ADD(rim(d + .02, p.z - .22, .024, .028), 13)
      float3 s = p - float3(.38, -.34, .25); float l = min(min(rod(s, float3(-.03, .38, 0), float3(.04, .28, 0), .042), rod(s, float3(-.36, .17, 0), float3(.36, .17, 0), .042)), min(min(rod(s, float3(.19, .17, 0), float3(.02, -.13, 0), .042), rod(s, float3(.02, -.13, 0), float3(-.34, -.35, 0), .042)), min(rod(s, float3(-.19, .17, 0), float3(-.02, -.13, 0), .042), rod(s, float3(-.02, -.13, 0), float3(.34, -.35, 0), .042)))); ADD(l, 20) }
""", ""),
    # The cap of a graduate, black, with a blue tassel
    "school": ("""
    float3 q = p - float3(0, .18, 0); { float3 c = q + float3(0, .40, 0); ADD(cyl(c, .54, .27, .06), 16) ADD(cyl(c + float3(0, .20, 0), .555, .055, .03), 14) } { float3 s = float3(q.x, rot(q.yz, .26)); float2 k = rot(s.xz, .785); float b = box(float3(k.x, s.y, k.y), float3(.80, .050, .80), .02); ADD(b, 10) ADD(max(box(float3(k.x, s.y, k.y), float3(.812, .030, .812), .02), -box2(k, float2(.775, .775), 0)), 13)
      ADD(egg(s - float3(0, .065, 0), float3(.10, .055, .10)), 13) ADD(rod(s, float3(0, .07, 0), float3(.80, .075, .34), .026), 14) } { float3 t = q - float3(.82, -.52, .40); ADD(rod(t, float3(0, .46, -.02), float3(0, .10, 0), .026), 14) ADD(egg(t - float3(0, .08, 0), float3(.075, .06, .075)), 13) ADD(max(length(t.xz) - .060 - .10 * clamp(-t.y, 0.0, .6) - .006 * cos(atan2(t.z, t.x) * 14), max(t.y - .06, -.36 - t.y)) * .8, 14) }
""", ""),
    # A steel cup with a pencil, a ruler and a brush
    "drawing": ("""
    { float3 c = p + float3(0, .46, 0); ADD(max(cyl(c, .46, .50, .03), -(cyl(c - float3(0, .10, 0), .41, .50, .01))), 12) ADD(ringy(c - float3(0, .49, 0), .44, .036), 13) ADD(cyl(c + float3(0, .10, 0), .468, .10, .02), 14) }
    { float3 q = float3(rot(p.xy - float2(-.34, .34), .20), p.z - .02); ADD(cyl(q, .115, .52, .03), 14) ADD(max(length(q.xz) - .115 * clamp((.80 - q.y) / .30, 0.0, 1.0), max(.50 - q.y, q.y - .78)) * .85, q.y > .69 ? 10.0 : 18.0) }
    { float3 q = float3(rot(p.xy - float2(.04, .40), -.02), p.z + .16); ADD(box(q, float3(.125, .62, .028), .012), 13) float y = clamp(round(q.y / .10), 0.0, 5.0) * .10; ADD(box(q - float3(.075, y, .03), float3(.045, .012, .006), .003), 10) }
    { float3 q = float3(rot(p.xy - float2(.38, .32), -.24), p.z - .04); ADD(cyl(q, .062, .46, .03), 15) ADD(cyl(q - float3(0, .48, 0), .085, .09, .02), 13) ADD(egg(q - float3(0, .68, 0), float3(.115, .20, .085)), 10) }
""", ""),
    # A pot of polished steel with black handles
    "recipes": ("""
    float3 q = p + float3(0, .20, 0); ADD(cyl(q, .74, .46, .12), 12) ADD(cyl(q + float3(0, .30, 0), .752, .050, .03), 14) ADD(ringy(q - float3(0, .46, 0), .74, .045), 13) { float l = egg(q - float3(0, .47, 0), float3(.72, .30, .72)); ADD(max(l, .47 - q.y), 13) } ADD(rod(q, float3(0, .74, 0), float3(0, .84, 0), .06), 13) ADD(egg(q - float3(0, .92, 0), float3(.16, .10, .16)), 10)
    { float3 s = float3(abs(q.x) - .76, q.y - .22, q.z); float b = length(float2(box2(s.xz, float2(.20, .20), .10), s.y)) - .055; ADD(max(b, -s.x - .04), 10) } { float3 s = float3(rot(q.xy - float2(.62, 1.02), -.5), q.z + .30); (void) s; }
""", ""),
    # A white mug with a blue band, on a steel saucer, and it steams
    "coffee": ("""
    float3 q = p + float3(.08, .24, 0); { float c = max(cyl(q, .56, .50, .10), -cyl(q - float3(0, .16, 0), .49, .50, .06)); ADD(c, 20) ADD(max(cyl(q, .568, .50, .10), abs(q.y + .06) - .15), 14) ADD(cyl(q - float3(0, .33, 0), .50, .03, .01), 40) } { float3 h_ = q - float3(.60, .0, 0); ADD(max(length(float2(length(h_.xy * float2(1, .92)) - .25, h_.z)) - .070, -(length(q.xz) - .52)), 20) }
    ADD(egg(p - float3(-.08, -.80, 0), float3(.96, .075, .78)), 13) for (int i = -1; i < 2; i++) ADD(steam(p - float3(-.08 + .27 * i, .64 + (i == 0 ? .08 : 0.0), 0), .23) , 12)
""", "if (id > 39) { m.col = lin(0x3B2115); m.coat = 1; m.coatrough = .03; }\n"),
    # Two tickets: a blue one with a star before a steel one
    "tickets": ("""
    for (int i = 0; i < 2; i++) { float3 q = float3(rot(p.xy - (i ? float2(-.03, -.12) : float2(.06, .20)), i ? .14 : -.20), p.z - (i ? .10 : -.06)); float d = box2(q.xy, float2(.98, .46), .07); d = max(d, .14 - length(float2(abs(q.x) - .98, q.y))); ADD(push(d, q.z, .035, .015), i ? 14.0 : 12.0)
      if (i) { ADD(rim(d + .06, q.z - .036, .012, .010), 20) float y = clamp(round(q.y / .14), -2.0, 2.0) * .14; ADD(push(box2(q.xy - float2(.46, y), float2(.016, .040), .012), q.z - .036, .012, .005), 20) ADD(push(star2(q.xy - float2(-.22, -.02), .27, .45) - .02, q.z - .045, .035, .02), 15) } }
""", ""),
    # A torch of black metal with a steel head, its glass lit
    "flashlight": ("""
    float3 q = float3(rot(p.xy, -.70), p.z); float y = q.y, r = length(q.xz); ADD(max(r - .215 - .010 * smoothstep(-.2, .2, cos(y * 40)) * smoothstep(.2, .1, abs(y + .36)), max(y - .22, -.92 - y)) * .8, 10) ADD(cyl(q + float3(0, .92, 0), .225, .05, .03), 13) ADD(cyl(q - float3(0, .16, 0), .232, .045, .02), 14)
    { float k = clamp((y - .22) / .30, 0.0, 1.0); ADD(max(r - mix(.225, .43, k * k * (3 - 2 * k)), max(.20 - y, y - .72)) * .7, 12) ADD(cyl(q - float3(0, .74, 0), .455, .075, .03), 13) ADD(cyl(q - float3(0, .80, 0), .385, .035, .02), 40) } ADD(box(q - float3(0, -.12, .215), float3(.070, .12, .05), .035), 14)
""", "if (id > 39) { m.col = lin(0xFFD37A); m.coat = 1; m.coatrough = .02; m.glow = lin(0xFFC24A) * 1.4; }\n"),
    # A compass in a steel case, a white face, a needle half blue
    "compass": ("""
    float3 q = p + float3(0, .10, 0); float r = length(q.xy); ADD(disc(q, .86, .13, .05), 12) ADD(hoop(q - float3(0, 0, .12), .78, .075), 13) ADD(disc(q - float3(0, 0, .115), .74, .03, .01), 20) ADD(cyl(p - float3(0, .80, 0), .10, .07, .02), 13) ADD(hoop(p - float3(0, .98, 0), .115, .036), 13)
    { float a = atan2(q.x, q.y), k = round(a / .3926991) * .3926991; float2 c = rot(q.xy, -k); bool big = abs(sin(2 * k)) < .1; ADD(push(box2(c - float2(0, .60), float2(big ? .030 : .015, big ? .085 : .045), .008), q.z - .147, .012, .005), big ? 10.0 : 11.0) }
    { float2 c = rot(q.xy, .62); float w = .135 * (1 - abs(c.y) / .52); float d = (abs(c.x) - w) * .93; ADD(max(push(d, q.z - .20, .028, .012), abs(c.y) - .52), c.y > 0 ? 14.0 : 11.0) } ADD(egg(q - float3(0, 0, .235), float3(.080, .080, .05)), 13)
""", ""),
    # A sheet that runs through a scanner, a blue line of light across it
    "scanner": ("""
    { float3 q = p - float3(0, .34, -.02); ADD(box(q, float3(.60, .62, .022), .010), 18) for (int i = 0; i < 4; i++) ADD(box(q - float3(i == 3 ? -.14 : 0, .40 - .19 * i, .022), float3(i == 3 ? .28 : .42, .034, .008), .004), i == 0 ? 14.0 : 11.0) }
    ADD(box(p - float3(0, -.46, .0), float3(1.0, .33, .34), .10), 10) ADD(box(p - float3(0, -.20, 0), float3(1.006, .030, .346), .02), 13) ADD(box(p - float3(0, -.125, .06), float3(.72, .030, .14), .02), 22) { float3 q = p - float3(0, -.72, .30); ADD(box(q, float3(.60, .020, .26), .010), 18) } ADD(box(p - float3(0, -.62, .335), float3(.70, .055, .02), .015), 19) ADD(egg(p - float3(.76, -.42, .345), float3(.075, .075, .035)), 14) ADD(egg(p - float3(.54, -.42, .345), float3(.050, .050, .03)), 15) ADD(box(p - float3(0, -.80, 0), float3(.94, .035, .30), .02), 13)
""", ""),
    # A steel key with a blue head on a ring
    "passwords": ("""
    float3 q = float3(rot(p.xy, .72), p.z); { float r = length(q.xy - float2(0, .52)); ADD(max(push(r - .42, q.z, .10, .05), .15 - length(q.xy - float2(0, .66))), 14) ADD(push(abs(r - .43) - .025, q.z, .06, .02), 13) ADD(push(abs(length(q.xy - float2(0, .66)) - .16) - .025, q.z, .115, .02), 13) }
    ADD(push(box2(q.xy - float2(0, -.38), float2(.115, .56), .04), q.z, .055, .02), 13) ADD(push(box2(q.xy - float2(0, .06), float2(.19, .070), .03), q.z, .08, .03), 13) ADD(push(box2(q.xy - float2(.20, -.80), float2(.17, .070), .02), q.z, .055, .02), 13) ADD(push(box2(q.xy - float2(.16, -.56), float2(.13, .060), .02), q.z, .055, .02), 13) ADD(push(box2(q.xy - float2(0, -.42), float2(.022, .44), .015), q.z - .055, .008, .004), 11)
    { float3 s = q - float3(0, .92, 0); ADD(length(float2(length(s.yz) - .24, s.x)) - .035, 12) }
""", ""),
    # A shield of black lacquer and blue in a steel frame, with a tick
    "security": ("""
    float d = shield(p.xy - float2(0, .06), 1.08); ADD(push(d + .02, p.z, .14, .08), p.x < 0 ? 14.0 : 10.0) ADD(rim(d, p.z - .05, .055, .075), 13) { float3 s = p - float3(0, -.02, .17); ADD(min(rod(s, float3(-.33, .02, 0), float3(-.09, -.24, 0), .080), rod(s, float3(-.09, -.24, 0), float3(.36, .30, 0), .080)), 20) }
""", ""),
    # A small helper for the desk: a steel head, a dark glass face with two blue eyes
    "assistant": ("""
    float3 q = p - float3(0, .10, 0); ADD(box(q, float3(.78, .60, .46), .30), 12) { float d = box2(q.xy, float2(.62, .42), .22); ADD(push(d, q.z - .44, .055, .03), 19) ADD(rim(d, q.z - .45, .024, .04), 13) } ADD(egg(float3(abs(q.x) - .26, q.y - .06, q.z - .505), float3(.090, .125, .035)), 22) { float t = clamp(atan2(q.x, -(q.y - .02)), -.62, .62); ADD(length(float3(q.xy - float2(0, .02) - float2(sin(t), -cos(t)) * .26, q.z - .505)) - .030, 22) }
    { float3 s = float3(abs(q.x) - .82, q.y, q.z); ADD(push(length(s.yz) - .22, s.x, .075, .03), 14) ADD(push(length(s.yz) - .11, s.x - .075, .02, .01), 13) } ADD(rod(q, float3(0, .58, 0), float3(0, .82, 0), .035), 13) ADD(egg(q - float3(0, .88, 0), float3(.10, .10, .10)), 15) ADD(cyl(p + float3(0, .62, 0), .26, .10, .02), 11) ADD(cyl(p + float3(0, .80, 0), .56, .095, .06), 10) ADD(cyl(p + float3(0, .72, 0), .50, .02, .01), 13)
""", ""),
    # A magnifying glass: a chrome ring, blue glass, a handle in leather
    "search": ("""
    float3 q = p - float3(-.20, .22, 0); float r = length(q.xy); ADD(length(float2(r - .60, q.z) * float2(1, .72)) - .085, 13) ADD(egg(q, float3(.565, .565, .10)), 40) { float3 s = float3(rot(p.xy - float2(-.20, .22), .785), p.z); s.y = -s.y; ADD(cyl(s - float3(0, .74, 0), .085, .11, .02), 13) ADD(cyl(s - float3(0, 1.08, 0), .135, .28, .07), 16) ADD(cyl(s - float3(0, .84, 0), .145, .035, .02), 14) ADD(cyl(s - float3(0, 1.35, 0), .125, .05, .03), 13) }
""", "if (id > 39) { float2 q = p.xy - float2(-.20, .22); m.col = mix(lin(0x8FC2FF), lin(0x1F66F5), smoothstep(-.4, .55, -q.y + .3 * q.x)); m.coat = 1; m.coatrough = .02; m.glow = m.col * .25 + float3(.5, .6, .7) * smoothstep(.02, -.02, abs(length(q) - .42) - .035) * smoothstep(.1, .4, q.y - q.x - .1); }\n"),
    # A blue arrow that comes down into a tray of steel
    "downloads": ("""
    { float d = min(box2(p.xy - float2(0, .46), float2(.20, .42), .05), tri2(p.xy, float2(-.44, .12), float2(.44, .12), float2(0, -.38)) - .05); ADD(push(d, p.z, .13, .05), 14) ADD(rim(d + .01, p.z - .10, .022, .035), 13) }
    { float2 a = float2(abs(p.x), p.y); float d = min(box2(p.xy - float2(0, -.80), float2(.96, .13), .06), box2(a - float2(.84, -.54), float2(.12, .36), .06)); ADD(push(d, p.z, .30, .05), 12) ADD(rim(d + .01, p.z - .28, .020, .03), 13) } ADD(box(p - float3(.62, -.80, .31), float3(.10, .040, .02), .015), 15)
""", ""),
    # A cloud of blue lacquer in a chrome frame
    "cloud": ("""
    float2 q = p.xy + float2(0, .10); float d = length(q - float2(-.54, -.10)) - .40; d = smin(d, length(q - float2(-.06, .22)) - .54, .06); d = smin(d, length(q - float2(.56, -.04)) - .43, .06); d = smin(d, box2(q - float2(0, -.30), float2(.92, .20), .19), .04); ADD(push(d + .03, p.z, .17, .10), 14) ADD(rim(d, p.z - .04, .050, .07), 13)
    { float3 s = p - float3(0, -.16, .19); ADD(min(min(rod(s, float3(0, -.24, 0), float3(0, .28, 0), .062), rod(s, float3(0, .28, 0), float3(-.20, .08, 0), .062)), rod(s, float3(0, .28, 0), float3(.20, .08, 0), .062)), 20) }
""", ""),
    # Two busts: a blue one before one of steel
    "people": ("""
    { float3 q = (p - float3(.42, .20, -.34)) / .92; ADD(bust(q * float3(1, 1, 1)) * .85, 12) } { float3 q = (p - float3(-.26, -.06, .16)) / 1.10; ADD(bust(q) * 1.0, 14) } { float3 q = p - float3(-.26, -.62, .16); ADD(cyl(q + float3(0, .06, 0), .60, .045, .02) , 13) }
""", ""),
    # A plant with glossy leaves in a black pot with a steel rim
    "plants": ("""
    { float3 q = p + float3(0, .66, 0); float k = clamp((q.y + .34) / .68, 0.0, 1.0); ADD(max(length(q.xz) - mix(.34, .46, k), abs(q.y) - .34) * .9, 10) ADD(cyl(q - float3(0, .34, 0), .505, .070, .03), 13) ADD(cyl(q + float3(0, .06, 0), .425, .030, .01), 14) }
    { float3 q = p + float3(0, .36, 0); ADD(leaf(q, 0.0, .66, .24), 40) ADD(leaf(q - float3(-.03, 0, .12), .72, .55, .21), 41) ADD(leaf(q - float3(.03, 0, .12), -.72, .55, .21), 41) ADD(leaf(q - float3(-.04, -.04, .24), 1.30, .42, .17), 40) ADD(leaf(q - float3(.04, -.04, .24), -1.30, .42, .17), 40) }
""", "if (id > 39) { m.col = lin(id > 40.5 ? 0x2FA36B : 0x1D7F52); m.coat = 1; m.coatrough = .12; m.glow = m.col * .10; }\n"),
    # A moon of steel with two amber stars
    "sleep": ("""
    float2 q = p.xy - float2(-.06, 0); float d = max(length(q) - .94, .80 - length(q - float2(.44, .30))); d = -smin(-(length(q) - .94), length(q - float2(.44, .30)) - .80, .05); ADD(push(d, p.z, .17, .09) * .95, 12) ADD(rim(d, p.z - .06, .028, .05), 13) ADD(push(star2(p.xy - float2(.42, .34), .30, .45) - .03, p.z, .09, .05), 15) ADD(push(star2(p.xy - float2(.80, -.16), .17, .45) - .02, p.z, .07, .04), 14)
""", ""),
    # Three polished stones on a blue dish
    "calm": ("""
    ADD(egg(p - float3(0, -.42, 0), float3(.76, .28, .54)), 10) ADD(egg(p - float3(.05, .06, 0), float3(.56, .23, .42)), 12) ADD(egg(p - float3(-.03, .44, 0), float3(.37, .18, .30)), 20) ADD(egg(p - float3(0, -.78, 0), float3(1.02, .13, .74)), 14) ADD(ringy(p - float3(0, -.755, 0) , .86, .02) , 13)
""", ""),
    # A leather ball, amber, with black seams
    "sports": ("""
    ADD(length(p) - .96, 40)
""", """if (id > 39) { float3 q = p / .96; q = float3(rot(q.xy, .35), q.z); float s = min(min(abs(q.x), abs(q.y)), min(abs(length(q.xy - float2(1.25, 0)) - .88), abs(length(q.xy + float2(1.25, 0)) - .88))); float3 k = cells(p * 30); m = stuff(15, p, n); m.col *= 1 - .28 * smoothstep(.30, .0, k.x); m.coatrough = .20; if (s < .030) m = stuff(10, p, n); m.glow += float3(.10, .07, .04) * smoothstep(.55, .95, dot(n, normalize(float3(-.45, .65, .55)))); }
"""),
    # A briefcase of stitched leather with two steel locks
    "work": ("""
    float3 q = p + float3(0, .16, 0); float d = box2(q.xy, float2(1.0, .66), .14); ADD(push(d, q.z, .26, .07), 16) ADD(max(push(d - .008, q.z, .27, .07), abs(q.z) - .025), 13) { float b = box2(q.xy - float2(0, .74), float2(.32, .20), .12); ADD(max(push(abs(b) - .050, q.z, .060, .04), .62 - q.y), 10) ADD(box(float3(abs(q.x) - .31, q.y - .67, q.z), float3(.075, .05, .085), .02), 13) }
    { float e = max(d + .075, .10 - q.y); (void) e; ADD(push(box2(q.xy - float2(0, .11), float2(1.0, .020), .01), q.z - .262, .012, .006), 13) } { float3 s = float3(abs(q.x) - .56, q.y - .11, q.z - .27); ADD(box(s, float3(.115, .145, .03), .02), 12) ADD(box(s - float3(0, -.03, .03), float3(.055, .055, .02), .015), 14) }
    { float t = abs(q.x) > .86 ? q.y : q.x; ADD(max(length(float2(d + .070, q.z - .262)) - .015, .035 - abs(fract(t / .11) - .5) * .11) * .7, 17) } for (int i = -1; i < 2; i += 2) ADD(egg(q - float3(.90 * i, -.56, .20), float3(.14, .14, .11)), 13)
""", ""),
    # A blue box with a white ribbon and a bow
    "gifts": ("""
    ADD(box(p - float3(0, -.42, 0), float3(.74, .50, .56), .04), 14) ADD(box(p - float3(0, .12, 0), float3(.84, .15, .65), .04), 14) ADD(box(p - float3(0, -.42, 0), float3(.17, .505, .567), .02), 20) ADD(box(p - float3(0, .12, 0), float3(.18, .157, .657), .02), 20) ADD(box(p - float3(0, .12, 0), float3(.848, .157, .16), .02), 20) ADD(box(p - float3(0, -.035, 0), float3(.848, .018, .658), .01), 13)
    { float3 q = float3(abs(p.x), p.y - .30, p.z); float2 s = rot(q.xy - float2(.06, .06), -.95); float l = length((s - float2(0, .36)) * float2(1.55, 1)) - .33; ADD(push(abs(l) - .040, q.z, .14, .04) * .8, 20) } ADD(box(p - float3(0, .36, 0), float3(.13, .115, .17), .07), 15)
""", ""),
    # A clipboard: leather, a steel clip, two things done
    "tasks": ("""
    float3 q = p + float3(0, .06, 0); float d = box2(q.xy, float2(.76, .92), .09); ADD(push(d, q.z + .04, .06, .03), 16) ADD(rim(d + .012, q.z - .0, .018, .025), 13) ADD(box(q - float3(0, -.07, .03), float3(.63, .76, .020), .008), 18) ADD(box(q - float3(0, .80, .07), float3(.36, .125, .055), .04), 13) { float r = length(q.xy - float2(0, .97)); ADD(push(abs(r - .13) - .035, q.z - .06, .035, .02), 13) }
    for (int i = 0; i < 3; i++) { float y = .38 - .38 * i; float b = box2(q.xy - float2(-.38, y), float2(.115, .115), .03); ADD(push(i < 2 ? b : abs(b) - .018, q.z - .055, .018, .008), i < 2 ? 14.0 : 11.0) if (i < 2) { float3 s = q - float3(-.38, y, .082); ADD(min(rod(s, float3(-.055, .0, 0), float3(-.015, -.045, 0), .022), rod(s, float3(-.015, -.045, 0), float3(.065, .05, 0), .022)), 20) } ADD(box(q - float3(.18, y, .055), float3(.29, .040, .012), .006), 11) }
""", ""),
    # A portable computer on which two people are seen
    "meetings": ("""
    float2 a = p.xy - float2(0, .22); float d = box2(a, float2(.88, .62), .07); ADD(push(d, p.z + .10, .045, .02), 10) ADD(rim(d + .012, p.z + .065, .018, .022), 13) ADD(push(d + .08, p.z + .052, .010, .004), 40)
    { float3 q = p - float3(0, -.52, .30); q = float3(q.x, rot(q.yz, -.10)); float w_ = box(q, float3(.98, .045, .42), .03); ADD(w_, 12) float2 k = float2(q.x - clamp(round(q.x / .15), -5.0, 5.0) * .15, q.z + .10 - clamp(round((q.z + .10) / .13), -1.0, 1.0) * .13); ADD(box(float3(k.x, q.y - .047, k.y), float3(.058, .014, .048), .008), 10) ADD(box(q - float3(0, .046, .29), float3(.24, .006, .085), .004), 11) }
    ADD(egg(p - float3(0, .79, -.05), float3(.025, .025, .015)), 22)
""", """if (id > 39) { float2 q = p.xy - float2(0, .22); m.coat = 1; m.coatrough = .02; bool left = q.x < 0; float2 s = float2(abs(q.x) - .40, q.y); m.col = left ? lin(0x0A55FF) : lin(0x2B313C); if (length((s - float2(0, .13)) * float2(1, .92)) < .155 || (length((s - float2(0, -.40)) * float2(.80, 1)) < .27)) m.col = lin(left ? 0xF2F6FF : 0xFFA51E); if (abs(q.x) < .014) m.col = float3(.01); m.glow = m.col * .65; }
"""),
}
