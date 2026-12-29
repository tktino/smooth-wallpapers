"""The new look, ten more: real things with material and light, each for one app.
A thing: (shape, look of its own ids from 40 on)."""

STUFF = """
static float3 room(float3 n, float much) { float y = 2 * n.z * n.y; float up = smoothstep(.10, .75, y), low = smoothstep(-.05, -.60, y); return float3(.93, .96, 1.0) * much * (.10 + .95 * up + .28 * low); }
static float line2(float2 p, float2 a, float2 b) { float2 e = b - a; return length(p - a - e * clamp(dot(p - a, e) / dot(e, e), 0.0, 1.0)); }
// a round bar from a to b, thick ra at the one end and rb at the other
static float bar_(float3 p, float3 a, float3 b, float ra, float rb) { float3 e = b - a; float t = clamp(dot(p - a, e) / dot(e, e), 0.0, 1.0); return (length(p - a - e * t) - mix(ra, rb, t)) * .9; }
static Look shiny(uint c, float r = .04) { Look m; m.col = lin(c); m.coat = 1; m.coatrough = r; return m; }
static Look dull(float3 p, uint c) { Look m; m.col = lin(c) * (.96 + .08 * noise(p * 40)); m.rough = .85; m.coat = .18; m.coatrough = .45; return m; }
static Look timber(float3 p, uint c) { Look m; m.col = lin(c) * (.80 + .40 * noise(float3(p.x * 3, p.y * 34, p.z * 34))); m.coat = .6; m.coatrough = .18; return m; }
static Look metal_(uint c, float r, float g) { Look m = steel(lin(c), r); m.glow = lin(c) * g; return m; }
// the three painted pictures of the flash cards, and of the prints: q from -1 to 1
static float3 picture_(int which, float2 q) { float3 c = lin(0xF3EBD8);
    if (which == 0) { c = lin(0xF3EBD8); if (length((q - float2(-.17, -.10)) * float2(1, .95)) < .42 || length((q - float2(.17, -.10)) * float2(1, .95)) < .42) c = lin(0xA81410); if (line2(q, float2(0, .24), float2(.08, .55)) < .055) c = lin(0x4A2A10); if (length((q - float2(.28, .46)) * float2(.6, 1.4)) < .17) c = lin(0x2E6B22); }
    else if (which == 1) { c = q.y < -.30 + .05 * sin(q.x * 11) ? lin(0x14467E) : lin(0xBFE0F2); if (q.y > -.34 && q.y < -.08 && abs(q.x) < .42 + (q.y + .08) * 1.1) c = lin(0x7A2E12); if (abs(q.x) < .035 && q.y > -.08 && q.y < .62) c = lin(0x3A2410); if (q.x > .05 && q.y > .0 && q.x < (.62 - q.y) * .8) c = lin(0xF6F3EA); if (q.x < -.05 && q.y > .02 && -q.x < (.50 - q.y) * .75) c = lin(0xC22A18); }
    else { c = lin(0x6FB6E6); float2 o = q - float2(0, .12); float r = length(o); if (r > .42 && r < .70 && cos(atan2(o.y, o.x) * 10) > .55) c = lin(0xF29A00); if (r < .34) c = lin(0xFFC21A); if (q.y < -.55 + .12 * cos(q.x * 3)) c = lin(0x2E6B34); }
    return c; }
static float3 view_(int which, float2 q) {
    if (which == 0) { float3 c = mix(lin(0xF7C9A0), lin(0x5C8FD0), smoothstep(-.2, .8, q.y)); if (q.y < .30 - abs(q.x + .25) * .95) c = lin(0x2F4A66); if (q.y < .12 - abs(q.x - .45) * .8) c = lin(0x20364E); if (q.y < .30 - abs(q.x + .25) * .95 && q.y > .10 - abs(q.x + .25) * .3) c = lin(0xEFF2F6); if (q.y < -.45) c = lin(0x24583A); return c; }
    if (which == 1) { float3 c = q.y < -.15 ? mix(lin(0x0B4C6E), lin(0x2A93B5), smoothstep(-1.0, -.15, q.y)) : mix(lin(0xFFD9A0), lin(0x7FB8E8), smoothstep(-.1, .8, q.y)); if (q.y >= -.15 && length(q - float2(.25, .12)) < .30) c = lin(0xFF8A2A); if (q.y < -.15 && abs(q.x - .25) < .22 && fract(q.y * 6) < .35) c = lin(0xFFC27A); return c; }
    float3 c = mix(lin(0x1F5228), lin(0x4F9A48), smoothstep(-1.0, 1.0, q.y)); float a = atan2(q.y, q.x); if (length(q) < .48 + .20 * abs(cos(a * 3))) c = lin(0xE0527A); if (length(q) < .17) c = lin(0xFFD23A); return c; }
static Look stuff(float id, float3 p, float3 n) { Look m; int k = int(id + .5);
    if (k == 10) m = dull(p, 0xD8CBA8);                          // card and print paper
    else if (k == 11) m = timber(p, 0x4A2410);                   // walnut
    else if (k == 12) { m = steel(lin(0x8C919C), .08); m.glow = room(n, .34); }
    else if (k == 13) m = metal_(0xC8922F, .12, .14);            // brass
    else if (k == 14) m = shiny(0x0A0A0C);                       // black enamel
    else if (k == 15) m = shiny(0xD9D4C8, .10);                  // china
    else if (k == 16) m = dull(p, 0x8E0A10);                     // red string
    else if (k == 17) m = dull(p, 0xB8432A);                     // coral label
    else if (k == 18) m = timber(p, 0xA8743A);                   // pale wood
    else if (k == 19) m = shiny(0x4A0A52);                       // plum
    else if (k == 20) { m.col = lin(0x10202E); m.coat = 1; m.coatrough = .01; m.glow = float3(.05, .09, .16) * smoothstep(-.2, .5, p.y) + float3(.5) * smoothstep(.05, .0, abs(fract((p.x + p.y) * 1.3) - .5) - .06) * .5; }
    else if (k == 21) { m = dull(p, 0x70360C); m.col *= .80 + .4 * noise(float3(p.x * 80, p.y * 14, p.z * 14)); m.coat = .5; m.coatrough = .2; }   // hair
    else if (k == 22) m = shiny(0xB0274F, .16);                  // strawberry icing
    else if (k == 23) m = dull(p * 2, 0xC99A55);                 // sponge
    else if (k == 24) { m = shiny(0xFFB21A); m.glow = lin(0xFF9A10) * 1.6 + float3(.5, .35, .05) * smoothstep(.0, .06, p.z); }   // flame
    else if (k == 25) { float c = fract(rot(p.xz, .35).x / .30 + .25); m = dull(p, c < .5 ? 0x04585E : 0xD8CBA8); m.coat = .4; m.coatrough = .2; }   // striped bucket
    else if (k == 26) { m = dull(p * 3, 0xE0BC62); m.col = mix(m.col, lin(0xA8691C), smoothstep(.45, .8, noise(p * 9))); m.glow = m.col * .08; }   // popcorn
    else if (k == 27 || k == 28) { float a = k == 28 ? abs(fract(p.x * 17) - .5) : abs(fract(p.x * 13) - .5); float b = fract((p.y + a * .09) * 30);
        m.col = lin(0xB07A06) * (.70 + .40 * smoothstep(.0, .5, b)) * (.78 + .44 * smoothstep(.05, .30, k == 28 ? a : .5 - a)); m.rough = .95; m.coat = .05; m.coatrough = .6; }   // mustard knit
    else if (k == 29) m = shiny(0x1E7A2E, .10);                  // green handle
    else if (k == 30) m = dull(p, 0x8A5A26);                     // kraft
    else if (k == 31) { m = shiny(0x067A78, .02); m.glow = lin(0x067A78) * .35; }   // turquoise stone
    else if (k == 32) m = shiny(0x0A2E8C, .15);                  // blue parcel
    else if (k == 33) m = shiny(fract((p.y + p.x * .8) * 9) < .5 ? 0x1D55B0 : 0xE8E2D4, .2);   // candle
    else if (k == 34) m = shiny(0xC2376A, .15);                  // pink parcel
    else if (k == 35) m = dull(p, 0xB9A77E);                     // twine
    else if (k == 36) { m = steel(lin(0xB8BCC4), .20); m.glow = room(n, .22) + float3(.10) * smoothstep(.6, 1.0, sin(p.y * 70)); }   // tin
    else if (k == 37) m = shiny(0x8E0D0C, .06);                  // red lacquer
    else if (k == 38) m = dull(p, 0x6A4804);                     // inside of the sweater
    else if (k == 39) { float a = atan2(p.x, p.y - .34); m = dull(p, 0xB07A06); m.col *= .72 + .42 * smoothstep(.0, .5, abs(fract(a * 7.0028) - .5)); }   // collar rib
    m.glow += float3(.13, .17, .25) * pow(1 - clamp(abs(n.z), 0.0, 1.0), 2.5);
    return m; }
"""

THINGS = {
    # Flash cards on a brass ring, fanned out, a small painted picture on each
    "cards": ("""
    float2 o = p.xy - float2(0, .52);
    for (int i = 0; i < 3; i++) { float a = i == 0 ? -.86 : (i == 1 ? .86 : 0.0); float2 q = rot(o, a) - float2(0, -.48); float z = p.z - (i == 2 ? .09 : (i == 1 ? .0 : -.07));
      float card = both(box2(q, float2(.36, .61), .08), -(length(q - float2(0, .48)) - .055), .01); ADD(push(card, z, .026, .012), 10)
      ADD(push(box2(q - float2(.0, -.21), float2(.29, .31), .03), z - .026, .006, .003), 40 + i) }
    { float3 r = p - float3(0, .70, 0); float up = .55 * r.x + .835 * r.z; float off = .835 * r.x - .55 * r.z; ADD(length(float2(length(float2(r.y, up)) - .184, off)) - .038, 13) }
""", """
    if (id > 39) { int i = int(id - 39.5); float a = i == 0 ? -.86 : (i == 1 ? .86 : 0.0); float2 q = rot(p.xy - float2(0, .52), a) - float2(0, -.48) - float2(0, -.21); m.col = picture_(i == 0 ? 2 : (i == 1 ? 0 : 1), q / float2(.29, .31)); m.rough = .8; m.coat = .5; m.coatrough = .2; }
"""),
    # A tin-can telephone, the red string hanging between in one loop
    "cans": ("""
    for (int i = 0; i < 2; i++) { float side = i == 0 ? -1.0 : 1.0; float3 q = p - float3(.56 * side, .12, 0); q.xy = rot(q.xy, .30 * side); float2 t = rot(q.yz, .42); q = float3(q.x, t.x, t.y);
      float can = cyl(q, .34, .44, .025); can = both(can, -cyl(q - float3(0, .12, 0), .305, .40, .01), .012); ADD(can, 36)
      ADD(ringy(q - float3(0, .44, 0), .325, .030), 36) ADD(ringy(q + float3(0, .44, 0), .335, .032), 36)
      ADD(both(cyl(q + float3(0, .03, 0), .352, .25, .008), -(length(q.xz) - .33), .006), 17)
      ADD(ringy(q - float3(0, .22, 0), .355, .016), 35) ADD(ringy(q + float3(0, .28, 0), .355, .016), 35) }
    { float x = clamp(p.x, -.50, .50); float y = -.82 + 1.96 * x * x; float slope = 3.92 * x; ADD((length(float3((p.y - y) / sqrt(1 + slope * slope), p.z - .02, p.x - x)) - .036) * .8, 16) }
    ADD(hoop(p - float3(0, -.72, .03), .135, .034), 16)
""", ""),
    # An old telegraph key: a brass lever with a black knob on a walnut base
    "key": ("""
    float3 q = p; { float2 a = rot(q.yz, .24); q = float3(q.x, a.x, a.y); a = rot(q.xz, -.10); q = float3(a.x, q.y, a.y); }
    ADD(box(q - float3(0, -.56, 0), float3(1.02, .11, .50), .06), 18) ADD(box(q - float3(0, -.69, 0), float3(1.08, .045, .55), .035), 14)
    ADD(push(abs(box2(q.xz, float2(.94, .42), .05)) - .016, q.y + .448, .012, .006), 13)
    { float3 s = float3(q.x - .02, q.y + .24, abs(q.z) - .17); ADD(box(s, float3(.085, .24, .035), .025), 13) ADD(disc(s - float3(0, .12, .05), .060, .025, .012), 12) }
    ADD(bar_(q, float3(-.98, .02, 0), float3(.72, .12, 0), .065, .075), 13)
    ADD(cyl(q - float3(.72, .24, 0), .070, .14, .02), 13) ADD(cyl(q - float3(.72, .37, 0), .27, .045, .04), 37) ADD(egg(q - float3(.72, .46, 0), float3(.27, .20, .27)), 37)
    ADD(cyl(q - float3(.72, -.30, 0), .10, .15, .025), 13)
    for (int i = 0; i < 2; i++) { float3 c = q - float3(-.66 + .37 * float(i), 0, -.27); ADD(cyl(c - float3(0, -.24, 0), .085, .22, .02), 12)
      for (int k = 0; k < 6; k++) { ADD(ringy(c - float3(0, -.38 + .072 * float(k), 0), .118, .036), 13) } ADD(cyl(c - float3(0, .03, 0), .155, .030, .02), 14) ADD(cyl(c - float3(0, -.445, 0), .155, .030, .02), 14) ADD(length(c - float3(0, .09, 0)) - .055, 13) }
    ADD(bar_(q, float3(-.95, .0, 0), float3(-.95, -.40, 0), .035, .035), 12) ADD(cyl(q - float3(-.95, -.40, 0), .085, .045, .02), 13)
    for (int i = 0; i < 2; i++) { float3 t = q - float3(.12 + .36 * float(i), -.40, .32); ADD(cyl(t, .075, .050, .02), 13) ADD(cyl(t - float3(0, .065, 0), .038, .040, .012), 12) }
""", ""),
    # Party glasses with a nose and a false moustache
    "glasses": ("""
    float3 s = float3(abs(p.x), p.y, p.z);
    ADD(hoop(s - float3(.45, .27, 0), .335, .078), 19) ADD(disc(s - float3(.45, .27, -.01), .315, .014, .008), 20)
    ADD(bar_(s, float3(0, .40, .02), float3(.17, .37, .02), .055, .055), 19)
    ADD(bar_(s, float3(.79, .33, 0), float3(.96, .34, -.10), .065, .055), 19) ADD(bar_(s, float3(.96, .34, -.10), float3(.99, .27, -.80), .055, .048), 19)
    ADD(disc(s - float3(.81, .33, .07), .032, .014, .008), 13)
    { float nose = smin(egg(p - float3(0, .04, .16), float3(.15, .26, .17)), egg(p - float3(0, -.10, .22), float3(.21, .17, .19)), .10); ADD(nose * .9, 17) }
    { float hair = bar_(s, float3(.0, -.30, .22), float3(.22, -.36, .24), .115, .165); hair = smin(hair, bar_(s, float3(.22, -.36, .24), float3(.50, -.45, .18), .165, .11), .03); hair = smin(hair, bar_(s, float3(.50, -.45, .18), float3(.72, -.41, .12), .11, .065), .03);
      hair = smin(hair, bar_(s, float3(.72, -.41, .12), float3(.83, -.28, .10), .065, .022), .02); ADD((hair + .004 * sin(s.x * 130 + s.y * 85)) * .8, 21) }
""", ""),
    # Three photo prints hung from a cord with wooden pegs
    "prints": ("""
    { float x = clamp(p.x, -1.02, 1.02); float y = .50 + .20 * x * x; ADD((length(float3(p.y - y, p.z, p.x - x)) - .024) * .85, 35) ADD(length(float3(abs(p.x) - 1.02, p.y - .708, p.z)) - .058, 35) }
    for (int i = 0; i < 2; i++) { float at = i == 0 ? -.47 : .47; float a = i == 0 ? -.10 : .11; float deep = i == 0 ? .06 : -.02; float top = .50 + .20 * at * at;
      float2 q = rot(p.xy - float2(at, top), a) - float2(0, -.60);
      ADD(push(box2(q, float2(.46, .60), .03), p.z - deep, .024, .010), 10) ADD(push(box2(q - float2(0, .070), float2(.39, .43), .01), p.z - deep - .024, .005, .002), 40 + i)
      float3 peg = float3(q.x, q.y - .61, p.z - deep - .045); ADD(box(peg, float3(.080, .175, .055), .025), 18) ADD(box(peg - float3(0, .0, .050), float3(.090, .022, .012), .007), 12) }
""", """
    if (id > 39) { int i = int(id - 39.5); float at = i == 0 ? -.47 : .47; float a = i == 0 ? -.10 : .11; float2 q = rot(p.xy - float2(at, .50 + .20 * at * at), a) - float2(0, -.60) - float2(0, .070); m.col = view_(i, q / float2(.39, .43)); m.rough = .8; m.coat = .8; m.coatrough = .06; }
"""),
    # A birthday cake with strawberry icing and three candles
    "cake": ("""
    float3 q = p; { float2 a = rot(q.yz, .30); q = float3(q.x, a.x, a.y); }
    ADD(cyl(q - float3(0, -.64, 0), .98, .040, .03), 15) ADD(ringy(q - float3(0, -.61, 0), .96, .022), 13)
    ADD(cyl(q - float3(0, -.33, 0), .76, .27, .03), 23) ADD(cyl(q - float3(0, -.33, 0), .772, .045, .02), 15)
    { float turn = atan2(q.x, q.z); float drip = .11 * pow(max(sin(turn * 11 + 1.3 * sin(turn * 3)), 0.0), .6) + .03 * sin(turn * 5);
      float top = cyl(q - float3(0, -.08, 0), .80, .17, .08); ADD(both(top, (-.10 - drip) - q.y, .05) * .8, 22) }
    for (int i = 0; i < 11; i++) { float a = 6.28318 * float(i) / 11; ADD(length(q - float3(.64 * sin(a), .09, .64 * cos(a))) - .085, 15) }
    for (int i = 0; i < 3; i++) { float3 c = q - float3(.33 * float(i - 1), .34, i == 1 ? .14 : -.10); ADD(cyl(c, .066, .27, .02), 33) ADD(cyl(c - float3(0, .29, 0), .012, .035, .006), 14)
      float3 f = c - float3(0, .41, 0); float flame = egg(f, float3(.072, .115, .072)); flame = smin(flame, bar_(f, float3(0, .02, 0), float3(0, .18, 0), .045, .004), .03); ADD(flame * .85, 24) }
""", ""),
    # A bucket of popcorn, heaped full
    "popcorn": ("""
    float3 q = p; { float2 a = rot(q.xz, .35); q = float3(a.x, q.y, a.y); }
    float wide = .46 + .18 * clamp((q.y + .85) / 1.10, 0.0, 1.0);
    { float body = both(both(abs(q.x) - wide, abs(q.z) - wide * .72, .06), abs(q.y + .30) - .55, .03); ADD(both(body, -both(abs(q.x) - wide + .045, abs(q.z) - wide * .72 + .045, .03), .012) * .92, 25) }
    ADD(box(q - float3(0, .05, 0), float3(.55, .12, .39), .05), 26)
    ADD(both(box(q - float3(0, .26, 0), float3(wide + .028, .040, wide * .72 + .028), .03), -both(abs(q.x) - wide + .05, abs(q.z) - wide * .72 + .05, .03), .012), 15)
    { const float3 at[17] = { float3(-.46, .34, .22), float3(-.16, .36, .28), float3(.16, .33, .26), float3(.46, .37, .18), float3(-.34, .55, .14), float3(.00, .56, .20), float3(.34, .54, .10), float3(-.50, .44, -.14), float3(.50, .46, -.16), float3(-.18, .73, .02), float3(.18, .72, .04), float3(.02, .86, -.06), float3(-.30, .45, -.26), float3(.28, .48, -.24), float3(.58, .30, .05), float3(-.60, .30, .03), float3(.00, .52, -.22) };
      for (int i = 0; i < 17; i++) { float3 c = q - at[i]; float a = float(i) * 2.4; float one = length(c - .065 * float3(cos(a), sin(a), .3)) - .105; one = smin(one, length(c - .065 * float3(cos(a + 2.1), sin(a + 2.1), .5)) - .095, .025); one = smin(one, length(c - .065 * float3(cos(a + 4.2), sin(a + 4.2), -.2)) - .11, .025); ADD(one * .9, 26) } }
""", ""),
    # A mustard knit sweater on a wooden hanger
    "sweater": ("""
    float2 a = float2(abs(p.x), p.y);
    float body = box2(p.xy - float2(0, -.32), float2(.49, .50), .10);
    body = smin(body, tri2(a, float2(0, .34), float2(.62, .06), float2(0, -.20)) - .04, .06);
    float arm = line2(a, float2(.50, .04), float2(.78, -.54)) - .165; float d = smin(body, arm, .03); d = both(d, -(length((p.xy - float2(0, .34)) * float2(1, 1.25)) - .22), .03);
    ADD(push(d, p.z, .15, .12) * .85, 27)
    ADD(push(length(p.xy - float2(0, .28)) - .265, p.z + .085, .035, .012), 38)
    ADD(push(box2(p.xy - float2(0, -.76), float2(.47, .085), .04), p.z, .165, .07), 28)
    { float2 c = rot(a - float2(.785, -.555), -.45); ADD(push(box2(c, float2(.165, .075), .04), p.z, .165, .07), 28) }
    ADD(push(abs(length((p.xy - float2(0, .34)) * float2(1, 1.25)) - .24) - .042, p.z - .10, .070, .04) * .8, 39)
    ADD(push(max(line2(p.xy, float2(.02, .26), float2(.25, -.05)) - .008, -1.0), p.z - .150, .006, .002), 28)
    ADD(bar_(float3(a, p.z), float3(0, .50, -.02), float3(.62, .23, -.02), .075, .055), 18)
    ADD(bar_(p, float3(0, .52, 0), float3(0, .66, 0), .028, .028), 12)
    { float3 c = p - float3(0, .79, 0); float ring = length(float2(length(c.xy) - .135, c.z)) - .030; ADD(max(ring, min(-c.x, -c.y - .02)), 12) ADD(length(c - float3(-.135, 0, 0)) - .036, 12) }
""", ""),
    # A small wire shopping trolley with parcels in it
    "trolley": ("""
    float3 q = p; { float2 a = rot(q.yz, .18); q = float3(q.x, a.x, a.y); a = rot(q.xz, .48); q = float3(a.x, q.y, a.y); }
    float t = clamp((q.y + .24) / .60, 0.0, 1.0); float hx = .54 + .14 * t; float hz = .30 + .10 * t; float side = abs(q.y - .06) - .30;
    { float x = q.x - .17 * clamp(round(q.x / .17), -3.0, 3.0); ADD(max(max(length(float2(x, abs(q.z) - hz)) - .022, side), abs(q.x) - hx) * .8, 12) }
    { float z = q.z - .19 * clamp(round(q.z / .19), -1.0, 1.0); ADD(max(max(length(float2(z, abs(q.x) - hx)) - .022, side), abs(q.z) - hz) * .8, 12) }
    ADD(max(length(float2(abs(q.z) - (.30 + .05), q.y - .06)) - .018, abs(q.x) - .61) * .9, 12)
    ADD(length(float2(box2(q.xz, float2(.68, .40), .09), q.y - .36)) - .045, 12) ADD(length(float2(box2(q.xz, float2(.54, .30), .08), q.y + .24)) - .038, 12)
    ADD(box(q - float3(0, -.25, 0), float3(.52, .022, .28), .01), 12)
    { float3 s = float3(q.x, q.y, abs(q.z) - .34); ADD(bar_(s, float3(-.66, .36, 0), float3(-.90, .58, 0), .040, .040), 12) ADD(bar_(s, float3(-.48, -.24, -.06), float3(-.52, -.56, -.01), .040, .040), 12) ADD(bar_(s, float3(.46, -.24, -.06), float3(.54, -.56, -.01), .040, .040), 12)
      float3 c = float3(abs(q.x - .01) - .53, q.y + .66, abs(q.z) - .33); ADD(hoop(c, .115, .060), 14) ADD(disc(c, .065, .045, .02), 12) }
    ADD(bar_(q, float3(-.91, .59, -.40), float3(-.91, .59, .40), .075, .075), 29)
    ADD(box(q - float3(-.26, .22, -.02), float3(.25, .40, .22), .03), 30) ADD(box(q - float3(-.26, .22, -.02), float3(.040, .406, .226), .008), 35)
    ADD(box(q - float3(.24, .14, .06), float3(.23, .33, .21), .03), 32) ADD(box(q - float3(.24, .14, .06), float3(.036, .336, .216), .008), 15)
    ADD(box(q - float3(.44, .25, -.17), float3(.15, .30, .13), .03), 34)
""", ""),
    # A brass wonder lamp with a turquoise stone
    "lamp": ("""
    ADD(egg(p - float3(-.06, -.20, 0), float3(.58, .31, .42)), 13)
    ADD(cyl(p - float3(-.06, -.52, 0), .17, .08, .02), 13) ADD(cyl(p - float3(-.06, -.64, 0), .38, .055, .045), 13) ADD(ringy(p - float3(-.06, -.58, 0), .26, .040), 13)
    { float spout = bar_(p, float3(.28, -.22, 0), float3(.66, -.14, 0), .19, .12); spout = smin(spout, bar_(p, float3(.66, -.14, 0), float3(.90, .06, 0), .12, .075), .15); spout = smin(spout, bar_(p, float3(.90, .06, 0), float3(1.03, .25, 0), .075, .095), .09);
      ADD(both(spout, -(length(p - float3(1.07, .32, 0)) - .075), .02), 13) }
    ADD((length(float2(length((p.xy - float2(-.66, -.08)) * float2(1, .85)) - .24, p.z)) - .058) * .9, 13)
    ADD(egg(p - float3(-.06, .09, 0), float3(.30, .13, .24)), 13) ADD(ringy(p - float3(-.06, .085, 0), .285, .030), 13) ADD(egg(p - float3(-.06, .235, 0), float3(.11, .075, .10)), 13) ADD(length(p - float3(-.06, .34, 0)) - .062, 31)
    ADD(egg(p - float3(-.06, -.19, .41), float3(.135, .165, .060)), 31) ADD(length(float2(length((p.xy - float2(-.06, -.19)) * float2(1, .82)) - .148, p.z - .42)) - .028, 13)
    ADD(both(egg(p - float3(-.06, -.20, 0), float3(.595, .322, .432)), abs(p.y + .02) - .022, .008), 13)
""", ""),
}
