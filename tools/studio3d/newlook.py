"""Real things with material and light, one scene each. A trial of a new look for the drawings for single apps.
A thing: (shape, look of its own ids from 40 on)."""

STUFF = """
static float3 room(float3 n, float much) { float y = 2 * n.z * n.y; float up = smoothstep(.10, .75, y), low = smoothstep(-.05, -.60, y); return float3(.93, .96, 1.0) * much * (.10 + .95 * up + .28 * low); }
static float grain(float3 p) { float3 k = cells(p * 46 + .35 * noise(p * 9)); return smoothstep(.02, .30, k.y - k.x); }
// about the distance to an ellipse with half axes r
static float oval(float2 p, float2 r) { return (length(p / r) - 1) * min(r.x, r.y); }
static float3 cab(float3 p) { float2 a = rot(p.xz, .95); return float3(a.x, p.y / 1.07, a.y); }      // the taxi's own directions: x to its nose, z to its near side
static float2 lid(float2 p) { return rot(p - float2(-.80, .60), .32); }                             // along the raised stick of the clapper
static Look enamel(uint c) { Look m; m.col = lin(c); m.coat = 1; m.coatrough = .04; return m; }
static Look paper(float3 p, uint c) { Look m; m.col = lin(c) * (.97 + .06 * noise(p * 40)); m.rough = .8; m.coat = .30; m.coatrough = .40; return m; }
static Look brass() { Look m = steel(lin(0xC08A2E), .16); m.glow = lin(0xC08A2E) * .10; return m; }
static float line2(float2 p, float2 a, float2 b) { float2 e = b - a; return length(p - a - e * clamp(dot(p - a, e) / dot(e, e), 0.0, 1.0)); }
static float bubble_back(float2 p) { return smin(box2(p - float2(-.18, .20), float2(.76, .56), .40), tri2(p, float2(-.74, -.12), float2(-.32, -.32), float2(-.86, -.70)) - .035, .10); }
static float bubble_front(float2 p) { return smin(box2(p - float2(.42, -.36), float2(.58, .40), .32), tri2(p, float2(.90, -.56), float2(.54, -.70), float2(1.00, -1.00)) - .03, .08); }
static float window_(float3 n, float2 at) { float3 r = 2 * n.z * n - float3(0, 0, 1); return smoothstep(.035, -.015, box2(rot(r.xy - at, .5), float2(.09, .17), .04)); }
// thick glaze: thin and light in the middle, deep where it has run to the edge
static Look glaze(float3 p, float3 n, float d, uint c, uint deep) { Look m = enamel(c); float k = smoothstep(-.17, -.02, d + .025 * noise(p * 9)); m.col = mix(lin(c), lin(deep), k) * (.96 + .08 * noise(p * 31)); m.coat = .55; m.coatrough = .26; m.glow = float3(.45, .50, .54) * window_(n, float2(-.46, .50)); return m; }
// white chalk on the slate: lines and tally strokes, no words
static float chalk_(float2 p) { float d = line2(p, float2(-.64, -.09), float2(.64, -.075)); d = min(d, line2(p, float2(-.64, -.33), float2(.64, -.34))); d = min(d, line2(p, float2(.05, -.33), float2(.04, -.56)));
    for (int g = 0; g < 2; g++) { float x = -.55 + .36 * float(g); for (int i = 0; i < 4; i++) d = min(d, line2(p, float2(x + .06 * float(i), .14), float2(x + .06 * float(i) + .02, -.02)) ); d = min(d, line2(p, float2(x - .04, .01), float2(x + .23, .11))); }
    d = min(d, abs(length((p - float2(.40, .06)) * float2(.8, 1.0)) - .085));
    d = min(d, line2(p, float2(-.57, -.21), float2(-.47, -.17))); d = min(d, line2(p, float2(-.47, -.17), float2(-.37, -.23))); d = min(d, line2(p, float2(-.37, -.23), float2(-.25, -.18))); d = min(d, line2(p, float2(-.25, -.18), float2(-.10, -.22)));
    d = min(d, line2(p, float2(.17, -.19), float2(.52, -.20))); d = min(d, line2(p, float2(-.52, -.45), float2(-.18, -.46))); d = min(d, line2(p, float2(.20, -.40), float2(.30, -.52))); d = min(d, line2(p, float2(.30, -.40), float2(.20, -.52))); d = min(d, line2(p, float2(.40, -.46), float2(.56, -.45)));
    return d; }
// black and white paint on wood, rubbed off along the edges
static Look striped(float2 a, float3 p, float edge) { float c = fract((a.x + a.y * .9) / .42); Look m = enamel(c < .5 ? 0x101015 : 0xE6E2D8); m.coat = .5; m.coatrough = .25;
    if (edge > .007 + .03 * (noise(p * 17) - .5)) { m.col = lin(0x6B503A) * (.85 + .3 * noise(float3(p.x * 4, p.y * 45, p.z * 45))); m.coat = .2; m.coatrough = .4; } return m; }
// the ring of numbers round the lock, drawn as on a counter
static Look numbers_(float2 p) { float2 q = (p - float2(-.22, .31)) / .81; float r = length(q); float turn = atan2(q.x, q.y) / 6.28318; Look m = enamel(0xD9D2BF); m.coat = .6; m.coatrough = .15;
    float tick = abs(fract(turn * 40 + .5) - .5) / 40 * 6.28318 * r; bool ink = tick < .0045 && r > .192 && r < .212;
    int i = (int(floor(turn * 8 + .5)) + 8) % 8; float a = float(i) * .785398; float2 c = q - float2(sin(a), cos(a)) * .158; const int bits[8] = {0x3F, 0x06, 0x5B, 0x4F, 0x66, 0x6D, 0x7D, 0x07}; int b = bits[i];
    float2 A = float2(-.012, .022), B = float2(.012, .022), C = float2(.012, 0), D = float2(.012, -.022), E_ = float2(-.012, -.022), F_ = float2(-.012, 0); float d = 1;
    if (b & 1) d = min(d, line2(c, A, B)); if (b & 2) d = min(d, line2(c, B, C)); if (b & 4) d = min(d, line2(c, C, D)); if (b & 8) d = min(d, line2(c, D, E_)); if (b & 16) d = min(d, line2(c, E_, F_)); if (b & 32) d = min(d, line2(c, F_, A)); if (b & 64) d = min(d, line2(c, F_, C));
    if (ink || d < .0055) m.col = lin(0x14141A); return m; }
static Look other(int k, float3 p, float3 n) { Look m = enamel(0x808080);
    if (k == 20) { m = paper(p, 0x8E0B0A); m.coat = .10; m.coatrough = .55; m.rough = .95; }                                    // red carton
    else if (k == 21) m = paper(p, 0xC9B994);                               // cream paper
    else if (k == 22) { m.col = lin(0x8A5A24) * (.85 + .3 * noise(float3(rot(float2(rot(p.xz, .30).x, p.y) - float2(.02, -.22), -.95) * float2(3, 55), 0))); m.coat = .6; m.coatrough = .2; }   // lacquered wood
    else if (k == 23) m = enamel(0xD18F00);                                 // taxi yellow
    else if (k == 24) { m.col = float3(.004, .008, .018); m.coat = 1; m.coatrough = .01; m.glow = float3(.015, .035, .075) * smoothstep(.0, .5, p.y); }   // window glass
    else if (k == 25) { m.col = float3(.010, .010, .012); m.rough = .75; m.coat = .2; m.coatrough = .5; }   // rubber
    else if (k == 26) { float3 q = cab(p); float c = fmod(floor(q.x / .085) + floor((q.y + .2) / .085) + 100.0, 2.0); m = enamel(c < .5 ? 0x0B0B0C : 0xE8E4DA); }  // checks
    else if (k == 27) { m = enamel(0xFFE9A8); m.glow = float3(.55, .45, .20); }                              // a lamp that is on
    else if (k == 28) m = enamel(0x083098);                                 // cobalt
    else if (k == 29) m = brass();
    else if (k == 30) m = enamel(0x3A189C);                                 // violet slate
    else if (k == 31) m = striped(p.xy, p, min(box2(p.xy - float2(0, .47), float2(.86, .115), .035) + .02, abs(p.z) - .115));
    else if (k == 32) { float2 a = lid(p.xy); m = striped(a, p, min(box2(a - float2(.84, .045), float2(.86, .112), .035) + .02, abs(p.z) - .115)); }
    else if (k == 33) m = enamel(0xD9D4C8);                                 // white paint
    else if (k == 34) m = glaze(p, n, bubble_back(p.xy), 0x07605F, 0x022A33);
    else if (k == 35) m = glaze(p, n, bubble_front(p.xy), 0xC9B994, 0x8A5A2C);
    else if (k == 36) { float c = smoothstep(.011, .005, chalk_(p.xy) + .012 * (noise(p * 60) - .5)); float dust = .5 + .5 * noise(p * 5); m.col = mix(float3(.012, .016, .017) * (.8 + .6 * dust), lin(0xE9E7DF), c * (.72 + .5 * noise(p * 90))); m.rough = .95; m.coat = .06; m.coatrough = .6; }
    else if (k == 37) { m = enamel(0x3A189C); m.col = lin(0x3A189C) * (.82 + .36 * noise(float3(p.x * 3, p.y * 38, p.z * 38))); m.coat = .7; m.coatrough = .14; }   // painted wood
    else if (k == 38) m = numbers_(p.xy);
    else if (k == 39) { m = steel(lin(0xD9A441), .10); m.glow = lin(0xD9A441) * .22; }   // gold
    return m; }
static Look stuff(float id, float3 p, float3 n) { Look m; int k = int(id + .5);
    float3 r = 2 * n.z * n - float3(0, 0, 1);                                                                                             // where a mirror looks
    if (k == 10) { m.col = lin(0x4C0513); m.coat = 1; m.coatrough = .02;                                                                  // deep green enamel, one window in it
        m.glow = float3(.62, .68, .72) * smoothstep(.035, -.015, box2(rot(r.xy - float2(-.46, .50), .5), float2(.11, .20), .05)); }
    else if (k == 11) { m.col = lin(0x50290F) * (.97 + .05 * noise(p * 14)); m.coat = .55; m.coatrough = .30; m.rough = .65; }            // smooth tan leather
    else if (k == 12) { m = steel(lin(0x8C919C), .07);                                                                                     // steel: bright sky, dark band, pale floor
        float sky = smoothstep(.30, .42, r.y) * (1 - .55 * smoothstep(.70, .95, r.y)); float side = smoothstep(.06, .0, abs(r.x + .62) - .08) + .7 * smoothstep(.05, .0, abs(r.x - .70) - .05);
        m.glow = float3(.92, .95, 1.0) * (.52 * sky + .40 * side + .12 * smoothstep(-.35, -.75, r.y)); }
    else if (k == 13) { float3 g = cells(p * 70); m.col = float3(.030, .026, .025) * (.55 + .9 * smoothstep(.0, .35, g.y - g.x)); m.rough = .95; }   // woven cloth
    else if (k == 14) { m.col = lin(0x6E4526); m.rough = .8; }                                                                            // thread
    else if (k == 15) { m.col = lin(0x34150A); m.coat = .4; m.coatrough = .34; m.rough = .7; }                                            // piping of the seam
    else if (k >= 20) m = other(k, p, n);
    m.glow += float3(.13, .17, .25) * pow(1 - clamp(abs(n.z), 0.0, 1.0), 2.5);                                                            // soft light from behind, along the edges
    return m; }
"""

THINGS = {
    # Over-ear headphones: two cups, each held on both sides by a steel fork, a steel band with a padded leather top
    "music": ("""
    float3 s = float3(abs(p.x), p.y, p.z); float K = 1.17; float3 c = (s - float3(.66, -.40, 0)) / K;
    // the shell: one rounded body, fuller on the outside
    { float d = push(oval(c.zy, float2(.31, .41)), c.x - .01, .10, .085); ADD(smin(d, egg(c - float3(.075, 0, 0), float3(.11, .34, .255)), .05) * .9 * K, 10) }
    ADD((length(float2(oval(c.zy, float2(.262, .355)), c.x - .122)) * .9 - .017) * K, 12)
    ADD(egg(c - float3(.165, 0, 0), float3(.042, .135, .10)) * K, 12)
    // the cushion: full and soft, pressed flat where it lies on the cup, a seam round its edge, cloth in the hole
    { float e = oval(c.zy, float2(.215, .31)); float pad = (length(float2(e, (c.x + .14) * 1.05)) - .105) * .85; ADD(both(pad, c.x + .085, .03) * K, 11)
      ADD((length(float2(e - .098, c.x + .155)) - .011) * K, 15) ADD((length(float2(e - .045, c.x + .236)) - .007) * K, 15) }
    ADD(push(oval(c.zy, float2(.135, .23)), c.x + .15, .025, .01) * K, 13)
    // the fork: a half ring round the shell, a pivot at the front and one at the back
    ADD(max((length(float2(oval(c.zy, float2(.355, .47)), c.x)) - .050) * .85, -c.y) * K, 12)
    { float3 q = float3(c.x, c.y, abs(c.z) - .350); ADD(push(length(q.xy) - .082, q.z, .055, .025) * K, 12) ADD(push(length(q.xy) - .032, q.z - .060, .010, .006) * K, 10) }
    ADD(box(s - float3(.66, .13, 0), float3(.055, .095, .075), .04), 12)
    // the band
    float e = oval(p.xy - float2(0, .11), float2(.66, .78));
    ADD(max(push(abs(e) - .033, p.z, .095, .022), .11 - p.y) * .9, 12)
    { float an = atan2(p.x, p.y - .11); float crease = .003 * pow(max(sin(an * 30), 0.0), 10.0) * smoothstep(.45, .62, abs(an));
      float cut = .47 - p.y; float pad = length(float2(e, p.z * .70)) - .102 + crease; ADD(both(pad, cut, .09) * .8, 11)
      // short single stitches
      ADD(both(both(pad - .004, abs(abs(p.z) - .098) - .006, .004), max(.55 - p.y, (abs(fract(an * 15) - .5) - .30) * .05), .004) * .7, 14) }
    ADD(box(float3(s.x - .535, s.y - .545, s.z), float3(.060, .09, .092), .05), 12)
""", ""),
    # A takeaway carton with a wire handle, chopsticks held by its paper sleeve
    "delivery": ("""
    float2 a = rot(p.xz, .30); float3 q = float3(a.x, p.y, a.y); float wide = .50 + .12 * clamp((q.y + .75) / 1.2, 0.0, 1.0);
    { float body = both(both(abs(q.x) - wide, abs(q.z) - wide * .78, .05), abs(q.y + .17) - .60, .05); float fold = both(abs(abs(q.x) - wide + .09) - .007, wide * .78 - .012 - q.z, .004); ADD(both(body, -fold, .006) * .9, 20) }
    ADD(both(box(q - float3(0, .54, 0), float3(.61, .13, .47), .02), (abs(q.z) + (q.y - .42) * 1.7 - .49) * .5, .02), 20)
    ADD(box(q - float3(0, .69, 0), float3(.56, .05, .045), .02), 20)
    ADD(both(both(abs(q.x) - wide - .014, abs(q.z) - wide * .78 - .014, .05), abs(q.y + .24) - .20, .02) * .95, 21)
    { float e = oval(q.xy - float2(0, .14), float2(.72, .80)); ADD(max((length(float2(e, q.z)) - .030), .14 - q.y) * .9, 12) }
    { float3 r = float3(abs(q.x) - .65, q.y - .14, q.z); ADD(push(length(r.yz) - .075, r.x, .06, .02), 12) }
    { float2 b = rot(q.xy - float2(.02, -.22), -.95); float z = q.z - .49;
      for (int i = 0; i < 2; i++) { float2 c = b - float2(.05 * float(i), (float(i) - .5) * .15); float r = .030 + .012 * clamp(c.x + .5, 0.0, 1.0);
        ADD(max(length(float2(c.y, z - .02)) - r, abs(c.x - .06) - .78), 22) }
      ADD(both(box2(q.xy - float2(.02, -.24), float2(.13, .20), .02), abs(q.z - .495) - .058, .02), 21) }
""", ""),
    # A small round cab seen from its near front corner
    "taxi": ("""
    float3 q = cab(p); float az = abs(q.z);
    { float body = box(q - float3(0, -.17, 0), float3(1.02, .25, .47), .20); float arch = length(float2(abs(q.x) - .62, q.y + .40)) - .275; ADD(both(body, -max(arch, .24 - az), .03), 23) }
    float s1 = (q.x + .08) * .86 + (q.y - .20) * .50 - .50; float s2 = -(q.x + .08) * .92 + (q.y - .20) * .40 - .52;
    float cabin = both(both(box(q - float3(-.08, .20, 0), float3(.66, .29, .42), .14), s1, .10), s2, .10); ADD(cabin, 23)
    { float d = both(box2(q.xy - float2(-.08, .24), float2(.50, .155), .08), max(s1, s2) + .085, .06); d = both(d, .032 - abs(q.x + .08), .02); ADD(push(d, q.z, .428, .008), 24) }
    ADD(both(both(cabin - .007, -max(s1, s2) - .015, .02), max(az - .33, abs(q.y - .25) - .15), .04), 24)
    ADD(push(box2(q.xy - float2(0, -.155), float2(.36, .085), .01), q.z, .475, .004), 26)
    { float3 w = float3(abs(q.x) - .62, q.y + .40, az - .43); ADD(length(float2(length(w.xy) - .150, w.z * .9)) - .090, 25) ADD(disc(w - float3(0, 0, .045), .105, .045, .03), 12) ADD(egg(w - float3(0, 0, .09), float3(.045, .045, .03)), 12) }
    ADD(box(float3(abs(q.x) - 1.02, q.y + .33, q.z), float3(.055, .055, .45), .045), 12)
    { float3 o = float3(q.x - 1.005, q.y + .11, az - .28); ADD(push(length(o.yz) - .095, o.x, .030, .02), 12) ADD(egg(o - float3(.02, 0, 0), float3(.045, .072, .072)), 27) }
    ADD(box(q - float3(-.10, .50, 0), float3(.11, .035, .25), .02), 12) ADD(box(q - float3(-.10, .61, 0), float3(.14, .095, .23), .08), 27)
""", ""),
    # A safe: cobalt enamel, a brass wheel on its door, a lock dial
    "bank": ("""
    ADD(box(p - float3(0, .03, -.04), float3(.80, .76, .48), .13), 28)
    ADD(push(box2(p.xy - float2(.02, .03), float2(.60, .57), .09), p.z - .46, .050, .025), 28)
    { float3 o = float3(p.x + .62, abs(p.y - .03) - .32, p.z - .50); ADD(cyl(o, .060, .13, .03), 29)
      float3 plate = float3(p.x + .50, abs(p.y - .03) - .32, p.z - .515); ADD(box(plate, float3(.10, .075, .018), .012), 29)
      ADD(disc(float3(plate.x - .045, abs(plate.y) - .038, plate.z - .022), .022, .016, .01), 12) }
    { float3 w = p - float3(.19, -.14, .66); ADD(hoop(w, .30, .048), 29)
      for (int i = 0; i < 3; i++) { float2 b = rot(w.xy, 1.0472 * float(i) + .26); ADD(max(length(float2(b.y, w.z)) - .032, abs(b.x) - .30), 29)
        ADD(length(float3(abs(b.x) - .37, b.y, w.z)) - .058, 29) }
      ADD(disc(w, .095, .060, .03), 29) ADD(disc(w + float3(0, 0, .09), .055, .08, .01), 12) }
    { float3 d = (p - float3(-.22, .31, .525)) / .81; ADD(disc(d, .235, .027, .012) * .81, 29) ADD(disc(d - float3(0, 0, .020), .216, .027, .007) * .81, 38) ADD(disc(d - float3(0, 0, .062), .105, .055, .025) * .81, 12) ADD(disc(d - float3(0, 0, .123), .055, .031, .015) * .81, 29) ADD(box(d - float3(0, .075, .121), float3(.010, .028, .010), .005) * .81, 25) }
    ADD(box(float3(abs(p.x) - .55, p.y + .80, abs(p.z + .04) - .28), float3(.13, .09, .12), .05), 12)
    ADD(push(abs(box2(p.xy - float2(.02, .03), float2(.615, .585), .10)) - .011, p.z - .445, .012, .006), 25)
""", ""),
    # A used clapperboard: a slate in a painted wooden frame, chalk strokes, two striped bars on a brass hinge
    "video": ("""
    { float2 a = p.xy - float2(0, -.20); float outer = box2(a, float2(.88, .57), .07); float inner = box2(a, float2(.74, .43), .03);
      ADD(push(both(outer, -inner, .012), p.z, .14, .035), 37) ADD(push(inner - .02, p.z, .075, .006), 36)
      ADD(disc(float3(abs(a.x) - .81, abs(a.y) - .50, p.z - .14), .030, .016, .012), 39) }
    ADD(push(box2(p.xy - float2(0, .47), float2(.86, .115), .035), p.z, .135, .035), 31)
    { float2 b = lid(p.xy); ADD(push(box2(b - float2(.84, .045), float2(.86, .112), .035), p.z, .135, .035), 32)
      ADD(push(box2(b - float2(.24, .045), float2(.17, .070), .02), p.z - .140, .016, .008), 39)
      ADD(disc(float3(abs(b.x - .28) - .085, b.y - .045, p.z - .160), .026, .012, .010), 12)
      ADD(push(box2(b - float2(1.55, -.070), float2(.085, .028), .01), p.z, .09, .012), 39) }
    ADD(push(box2(p.xy - float2(-.56, .47), float2(.17, .070), .02), p.z - .140, .016, .008), 39)
    ADD(disc(float3(abs(p.x + .52) - .085, p.y - .47, p.z - .160), .026, .012, .010), 12)
    ADD(push(box2(p.xy - float2(.70, .585), float2(.085, .030), .01), p.z, .09, .012), 12)
    { float3 pin_ = p - float3(-.80, .59, .0); ADD(disc(pin_ - float3(0, 0, .12), .17, .050, .025), 39) ADD(disc(pin_ - float3(0, 0, .185), .065, .028, .012), 12) ADD(box(pin_ - float3(0, 0, .215), float3(.045, .010, .008), .004), 25) }
""", ""),
    # Two speech bubbles of thick glazed clay with a gold rim, three beads set into the front one
    "chat": ("""
    { float d = bubble_back(p.xy); ADD(push(d, p.z + .14, .17, .085) * .9, 34) ADD(push(abs(d + .085) - .020, p.z - .030, .018, .014) * .9, 39) }
    { float d = bubble_front(p.xy); ADD(push(d, p.z - .24, .15, .08) * .9, 35) ADD(push(abs(d + .078) - .019, p.z - .390, .017, .013) * .9, 39) }
    { float3 o = float3(p.x - .42 - clamp(round((p.x - .42) / .23), -1.0, 1.0) * .23, p.y + .36, p.z - .392); ADD(hoop(o, .075, .017), 39) ADD(length(o) - .066, 34) }
""", ""),
}
