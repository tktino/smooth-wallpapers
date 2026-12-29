"""More real things, the same way as in real.py: the walkie-talkies and what comes after the sixteen of the preview."""

HEAD = """
static float3 walkie(float3 p, int k) { float3 q = p - (k == 0 ? float3(-.36, .02, -.20) : float3(.34, -.16, .16)); return float3(rot(q.xy, k == 0 ? -.10 : .09), q.z); }
static float land(float2 g, float2 c, float2 r) { return length((g - c) / r) - 1; }
// where there is land, roughly as on a school globe: length and width in degrees, below nothing is land
static float lands(float2 g) { float d = min(land(g, float2(-103, 47), float2(27, 16)), land(g, float2(-90, 62), float2(34, 9))); d = min(d, min(land(g, float2(-98, 32), float2(17, 10)), land(g, float2(-101, 21), float2(6, 9)))); d = min(d, land(g, float2(-86, 13), float2(6, 3)));
    d = min(d, min(land(g, float2(-61, -5), float2(17, 13)), min(land(g, float2(-60, -20), float2(12, 16)), land(g, float2(-68, -41), float2(5, 13))))); d = min(d, land(g, float2(-41, 72), float2(15, 10)));
    d = min(d, min(land(g, float2(4, 19), float2(20, 14)), min(land(g, float2(20, 4), float2(16, 15)), land(g, float2(25, -16), float2(12, 18))))); d = min(d, min(land(g, float2(42, 8), float2(8, 5)), land(g, float2(47, -19), float2(2.6, 6))));
    d = min(d, min(land(g, float2(10, 49), float2(13, 5)), min(land(g, float2(30, 54), float2(20, 9)), land(g, float2(-4, 40), float2(5.5, 4))))); d = min(d, min(land(g, float2(-2, 54), float2(3, 4.5)), min(land(g, float2(16, 63), float2(7, 7)), land(g, float2(13, 42), float2(2.6, 5)))));
    d = min(d, min(land(g, float2(85, 58), float2(60, 14)), min(land(g, float2(62, 33), float2(22, 9)), land(g, float2(46, 24), float2(9, 9))))); return min(d, min(land(g, float2(78, 21), float2(8, 12)), land(g, float2(105, 34), float2(22, 14)))); }
static float bars(float x, float n) { return abs(fract(x * n) - .5) / n; }
static Look china(float3 c) { Look m; m.col = c; m.coat = 1; m.coatrough = .025; m.rough = .6; return m; }
static Look rubber(uint c) { Look m; m.col = lin(c); m.rough = .85; m.coat = .22; m.coatrough = .48; return m; }
"""

REAL = {
    # A pair of walkie-talkies, one a little in front
    "Messages": ("""
    for (int k = 0; k < 2; k++) { float3 q = walkie(p, k); float d = box(q, float3(.335, .54, .175), .085); d = max(d, -(push(box2(q.xy - float2(0, .02), float2(.255, .43), .06), q.z - .185, .022, .008))); ADD(d, 10 + k)
      ADD(push(box2(q.xy - float2(0, .29), float2(.205, .105), .03), q.z - .165, .016, .006), 12)
      { float2 g = q.xy - float2(0, -.03); float hole = length(float2(bars(g.x + .0325, 15.4), bars(g.y + .0325, 15.4)) * 1.0) ; float s = push(length(g) - .175, q.z - .165, .020, .008); ADD(max(s, -(max(.0, abs(q.z - .185) - .02) + hole - .019)) * .8, 13) }
      { float3 b = float3(q.x - clamp(round(q.x / .14), -1.0, 1.0) * .14, q.y + .305, q.z - .170); ADD(box(b, float3(.050, .038, .028), .020), 14) }
      ADD(box(q - float3(-.345, .12, 0), float3(.030, .17, .075), .020), 13)
      ADD(cyl(q - float3(-.20, .585, 0), .085, .055, .015), 13) ADD(rod(q, float3(-.20, .60, 0), float3(-.20, 1.05, 0), .050 - .012 * clamp(q.y - .6, 0.0, .5)) * .95, 13) ADD(length(q - float3(-.20, 1.07, 0)) - .060, 13)
      ADD(cyl(q - float3(.17, .60, 0), .095 + .005 * cos(atan2(q.z, q.x - .17) * 18), .065, .015) * .9, 15) }
""", """
    if (id < 10.5) { m = lacquer(lin(0xD96A06), .13); m.coat = .7; } else if (id < 11.5) { m = lacquer(lin(0x0B4A9C), .13); m.coat = .7; }
    else if (id < 12.5) { int k = walkie(p, 1).z > .1 && abs(walkie(p, 1).x) < .3 && abs(walkie(p, 1).y) < .5 ? 1 : 0; float3 q = walkie(p, k); m = black(.02); m.glow = lin(0x9FD36A) * .42; float2 s = q.xy - float2(-.02, .29); if (num((s - float2(.08, 0)) / .125, k == 0 ? 4 : 7) < .075) m.glow = float3(.02, .04, .01); for (int i = 0; i < 4; i++) if (max(abs(s.x + .15 - .036 * float(i)) - .011, abs(s.y + .05 - .014 * float(i)) - .012 - .014 * float(i)) < 0) m.glow = float3(.02, .04, .01); }
    else if (id < 13.5) m = rubber(0x1A1B1E); else if (id < 14.5) m = rubber(0x9A9C9E); else m = steel(lin(0xDCDCD8), .12);
"""),
    # A film camera with two reels on top, painted in crackle black
    "Video": ("""
    float3 q = p - float3(-.10, -.02, 0);
    ADD(box(q - float3(0, -.33, 0), float3(.62, .33, .26), .05), 10) ADD(box(q - float3(0, -.33, .262), float3(.52, .24, .014), .012), 11)
    for (int k = 0; k < 2; k++) { float3 c = q - (k == 0 ? float3(-.40, .37, 0) : float3(.37, .46, 0)); float R = k == 0 ? .37 : .43; float a = atan2(c.y, c.x), s = 6.28319 / 5; float2 e = rot(c.xy, round((a - .4 - float(k)) / s) * s + .4 + float(k)); float holes = length((e - float2(R * .60, 0)) * float2(1, .86)) - R * .215;
      float side = max(disc(float3(c.xy, abs(c.z) - .105), R, .014, .008), -holes); ADD(side * .9, 12) ADD(disc(c, R * .86, .085, .01), 13) ADD(disc(c, .085, .150, .02), 12) ADD(disc(c, .035, .185, .01), 14) }
    { float3 l = (q - float3(.62, -.30, 0)).yxz; ADD(cyl(l - float3(0, .06, 0), .175, .08, .02), 12) ADD(cyl(l - float3(0, .20, 0), .145, .10, .015), 14) ADD(max(cyl(l - float3(0, .36, 0), .150 + .28 * (l.y - .30), .085, .01), -cyl(l - float3(0, .44, 0), .125 + .28 * (l.y - .30), .12, .01)) * .85, 14) ADD(egg(l - float3(0, .32, 0), float3(.13, .05, .13)), 15) }
    { float3 c = q - float3(-.20, -.33, .29); ADD(disc(c, .115, .025, .01), 12) ADD(rod(c, float3(0, 0, .05), float3(.20, -.10, .05), .022), 12) ADD(rod(c, float3(.20, -.10, .05), float3(.20, -.10, .16), .040), 16) }
    ADD(box(q - float3(.28, -.25, .282), float3(.115, .040, .012), .01), 12) ADD(cyl(q - float3(.05, -.71, 0), .22, .05, .015), 12) ADD(box(q - float3(-.70, -.20, .10), float3(.10, .075, .075), .03), 14)
""", """
    if (id < 10.5) { m = black(.30); m.col = float3(.022, .023, .026); m.bs = 34; m.bh = .0035; } else if (id < 11.5) { m = lacquer(lin(0x0E5A60), .12); m.bs = 34; m.bh = .0008; } else if (id < 12.5) m = steel(lin(0xD6D6D2), .16); else if (id < 13.5) { m.col = float3(.035, .022, .018); m.coat = 1; m.coatrough = .12 + .06 * sin(length(p.xy) * 400); } else if (id < 14.5) m = black(.20); else if (id < 15.5) m = lens(n, float3(p.y + .32, p.z, 0) * 1.6); else m = lacquer(lin(0xB3150E), .06);
"""),
    # A globe in half a ring of brass, on a foot painted black
    "Browser": ("""
    float3 q = p - float3(0, .16, 0);
    ADD(length(q) - .72, 10)
    { float3 e = float3(rot(q.xy, -.41), q.z); float a = atan2(e.y, e.x); float ring_ = max(box2(float2(length(e.xy) - .815, e.z), float2(.030, .050), .012), e.x - .10 * step(.0, 1.0)); ADD(ring_ * .9, 11) ADD(rod(e, float3(0, .70, 0), float3(0, .90, 0), .026), 11) ADD(rod(e, float3(0, -.70, 0), float3(0, -.90, 0), .026), 11) ADD(length(e - float3(0, .90, 0)) - .050, 11) (void) a; }
    { float3 f = p - float3(-.06, -.80, 0); float r = length(f.xz); ADD(cyl(f - float3(0, -.12, 0), .44, .045, .03), 12) ADD(cyl(f - float3(0, -.055, 0), .33, .035, .025), 12) ADD(smin(cyl(f - float3(0, .02, 0), .085, .12, .02), egg(f - float3(0, .02, 0), float3(.13, .065, .13)), .05), 12) ADD(cyl(f - float3(0, -.085, 0), .395, .010, .005), 11) (void) r; }
""", """
    if (id < 10.5) { float3 q = p - float3(0, .16, 0); float3 e = normalize(float3(rot(q.xy, -.41), q.z)); float2 g = float2(atan2(e.x, e.z) * 57.3 + 2, asin(clamp(e.y, -1.0, 1.0)) * 57.3); float k = lands(g) + .20 * noise(float3(g * .09, 2)) + .10 * noise(float3(g * .24, 5));
      m = lacquer(mix(lin(0x0B4C8C), lin(0x2C86B8), smoothstep(.55, .0, k)), .05); if (k < 0) { float dry = smoothstep(-.1, .35, noise(float3(g * .035, 7)) + .35 * exp(-pow((abs(g.y - 2) - 22) / 9, 2.0))); m.col = mix(lin(0x3F7C34), lin(0xC79A4E), dry); if (g.y > 66) m.col = float3(.75, .78, .80); } if (k > 0 && k < .030) m.col = m.col * .6; if (g.y < -74) m.col = float3(.75, .78, .80);
      float2 l = abs(fract(g / 30 + .5) - .5) * 30; l.x = l.x * max(.2, cos(g.y / 57.3)); if (min(l.x, l.y) < .28) m.col = m.col * .72; }
    else if (id < 11.5) m = steel(lin(0xE0AE50), .13); else m = lacquer(float3(.016, .016, .020), .05);
"""),
    # A pocket calculator of brushed metal: round keys, green digits
    "Calculator": ("""
    float3 q = tip(p, .16);
    { float d = box(q, float3(.66, .94, .12), .07); d = max(d, -(push(box2(q.xy - float2(0, .60), float2(.54, .195), .04), q.z - .125, .035, .010))); ADD(d, 10) } ADD(box(q + float3(0, 0, .045), float3(.675, .955, .085), .07), 11)
    ADD(push(box2(q.xy - float2(0, .60), float2(.52, .175), .03), q.z - .090, .014, .006), 12)
    { float2 c = float2(clamp(round((q.x + .42) / .28), 0.0, 3.0), clamp(round((q.y + .70) / .255), 0.0, 3.0)); float2 e = q.xy - float2(c.x * .28 - .42, c.y * .255 - .70); float k = c.x > 2.5 ? (c.y < .5 ? 15 : 14) : 13; float3 b = float3(e, q.z - .125); ADD(push(length(e) - .108, b.z, .050, .022), k) ADD(push(abs(length(e) - .120) - .008, q.z - .118, .008, .004), 11) }
""", """
    float3 q = tip(p, .16); float2 c = float2(clamp(round((q.x + .42) / .28), 0.0, 3.0), clamp(round((q.y + .70) / .255), 0.0, 3.0)); float2 e = q.xy - float2(c.x * .28 - .42, c.y * .255 - .70);
    if (id < 10.5) { m = brushed(q, 0xC2C6CC, .28); m.glow = float3(.05, .055, .06); } else if (id < 11.5) m = black(.25);
    else if (id < 12.5) { m = black(.015); m.glow = float3(.004, .012, .008); float2 s = q.xy - float2(.36, .60); s.x = s.x - .06 * s.y; float d = min(num(s / .20, 4), min(num((s + float2(.20, 0)) / .20, 6), num((s + float2(.40, 0)) / .20, 3))); if (d < .052) m.glow = lin(0x4CFF9A) * 1.5; else m.glow += lin(0x2CE07A) * .10 * exp(-max(.0, d - .05) * 9); }
    else { uint k = id < 13.5 ? 0x26282C : id < 14.5 ? 0x8D9298 : 0xD9560A; m = lacquer(lin(k), .16); int j = int(c.x + c.y * 3 + .5) - 2; float d = 9; if (id < 13.5) { if (c.y < .5) d = c.x < .5 ? num(e / .115, 0) : c.x < 1.5 ? length(e / .115 + float2(0, .3)) : min(abs(length(e / .12) - .36), 9.0); else d = num(e / .115, j); if (c.y < .5 && c.x > 1.5) d = min(length(e / .115 - float2(0, .27)), min(length(e / .115 + float2(0, .27)), seg2(e / .115, float2(-.3, 0), float2(.3, 0)))); }
      else { float2 g = e / .115; float a = seg2(g, float2(-.30, 0), float2(.30, 0)), b = seg2(g, float2(0, -.30), float2(0, .30)); d = c.y < .5 ? min(seg2(g, float2(-.3, .13), float2(.3, .13)), seg2(g, float2(-.3, -.13), float2(.3, -.13))) : c.y < 1.5 ? min(a, b) : c.y < 2.5 ? a : min(seg2(g, float2(-.22, -.22), float2(.22, .22)), seg2(g, float2(-.22, .22), float2(.22, -.22))); }
      if (d < .070 && n.z > .6) m.col = id < 14.5 && id > 13.5 ? float3(.02) : float3(.80); }
"""),
    # An address book in teal linen, thumb tabs in five colors
    "Contacts": ("""
    float3 q = p;
    { float cover = push(box2(q.xy - float2(-.04, 0), float2(.72, .90), .05), abs(q.z) - .150, .022, .012); cover = min(cover, max(length(float2(q.x + .745, q.z * .62)) - .105, abs(q.y) - .90)); ADD(cover * .95, 10) }
    ADD(box(q - float3(-.03, 0, 0), float3(.695, .865, .130), .008), 11)
    { float k = clamp(round((q.y - .02) / .335), -2.0, 2.0); float3 b = q - float3(.735, k * .335 + .02, -.055 * k); ADD(push(box2(b.xy, float2(.120, .150), .050), b.z, .012, .005), 13 + k) }
    { float2 b = q.xy - float2(.02, .16); float bust_ = min(length(b - float2(0, .13)) - .125, max(length((b + float2(0, .26)) / float2(1.12, 1)) - .235, -b.y - .235)); ADD(push(bust_, q.z - .170, .012, .006) * .9, 16) ADD(push(abs(box2(b - float2(0, -.02), float2(.36, .41), .06)) - .010, q.z - .170, .007, .003), 16) }
    ADD(box(q - float3(.50, 0, 0), float3(.034, .912, .186), .012), 17)
""", """
    if (id < 10.5) { m = cloth(p, lin(0x0B5A5C)); float g = sin(p.x * 330) * sin(p.y * 330); m.col = m.col * (1 + .22 * g); } else if (id < 11.02) { if (abs(p.z) < .14 && p.x < .67) { m = paper(p, 0xE6DEC8); m.col = m.col * (.82 + .18 * sin(p.z * 420)); } else m = rubber(0xC4170E); }
    else if (id < 15.5) { int k = int(id + .5) - 11; m = board(p, k == 1 ? 0xDB7A0A : k == 2 ? 0xE2B40E : k == 3 ? 0x3C8A2E : 0x1C5AA6); m.coat = .3; m.coatrough = .4; } else if (id < 16.5) m = steel(lin(0xE2B45C), .20); else m = rubber(0x14181C);
"""),
    # A wallet of dark red leather, stitched, two plain notes and a card looking out
    "Wallet": ("""
    float3 q = p + float3(0, .10, 0); float bulge = .035 * (1 - q.x * q.x) * smoothstep(-.6, .2, q.y);
    { float b = push(box2(q.xy, float2(.92, .60), .10), q.z + .085, .042, .030); float f = push(box2(q.xy - float2(0, -.045), float2(.92, .555), .10), q.z - .070 - bulge, .042, .030); float d = min(b, f); d = min(d, max(length(float2(q.y + .555, (q.z + .008) * .72)) - .085, abs(q.x) - .84)); ADD((d + .004 * (1 - grain(p * 1.6)) * step(d, .05)) * .8, 10)
      float line = abs(box2(q.xy - float2(0, -.045), float2(.865, .50), .07)) - .008; float a = abs(q.x) > .80 ? q.y : q.x; ADD(max(push(line, q.z - .114 - bulge, .010, .004), abs(fract(a * 15) - .5) * .066 - .023) * .7, 11) }
    { float3 a = q - float3(-.06, .20, -.010 + .02 * sin(q.x * 4)); a = float3(rot(a.xy, .05), a.z); ADD(push(box2(a.xy, float2(.76, .56), .01), a.z, .007, .003) * .9, 12) float3 b = q - float3(.05, .14, .022 + .015 * sin(q.x * 3 + 1)); b = float3(rot(b.xy, -.04), b.z); ADD(push(box2(b.xy, float2(.76, .56), .01), b.z, .007, .003) * .9, 13) }
    { float3 s = q - float3(.80, -.02, .125 + bulge); ADD(push(box2(s.xy, float2(.17, .115), .10), s.z, .024, .015), 10) ADD(disc(s - float3(-.055, 0, .026), .055, .020, .012), 14) }
""", """
    if (id < 10.5) m = leather(p * 1.6, 0x7A1420); else if (id < 11.5) { m.col = lin(0xE0B98A); m.rough = .8; } else if (id < 13.5) { float3 q = p + float3(0, .10, 0); float2 a = id < 12.5 ? rot(q.xy - float2(-.06, .20), .05) : rot(q.xy - float2(.05, .14), -.04); m = paper(p, id < 12.5 ? 0x5E9C6A : 0xC98A5A); float e = abs(box2(a, float2(.70, .50), .04)); if (e < .008) m.col = m.col * .5; if (box2(a, float2(.70, .50), .04) < 0) m.col = m.col * (1 - .16 * step(.2, sin(a.x * 60 + 6 * sin(a.y * 9)))); } else m = steel(lin(0xDDB25C), .10);
"""),
    # A small bank of pale marble: steps, four columns, a gable, a bronze door
    "Bank": ("""
    float3 q = p - float3(0, -.02, 0);
    for (int k = 0; k < 3; k++) { float t = float(k); ADD(box(q - float3(0, -.86 + .10 * t, 0), float3(1.0 - .06 * t, .052, .60 - .06 * t), .010), 10) }
    ADD(box(q - float3(0, -.12, -.12), float3(.78, .52, .30), .01), 11) ADD(box(q - float3(0, -.27, .19), float3(.17, .34, .02), .01), 12)
    { float x = clamp(round((q.x + .69) / .46), 0.0, 3.0) * .46 - .69; float3 c = float3(q.x - x, q.y + .12, q.z - .33); float r = .098 - .016 * (c.y + .43); ADD((max(length(c.xz) - r + .006 * smoothstep(-.2, .8, cos(atan2(c.z, c.x) * 16)), abs(c.y) - .43)) * .8, 10) ADD(box(float3(c.x, abs(c.y) - .455, c.z), float3(.130, .030, .130), .008), 10) ADD(cyl(float3(c.x, abs(c.y) - .415, c.z), .118, .018, .012), 10) }
    ADD(box(q - float3(0, .445, .02), float3(.90, .075, .46), .010), 10) ADD(box(q - float3(0, .535, .02), float3(.95, .022, .50), .008), 10)
    { float g = tri2(q.xy, float2(-.93, .555), float2(.93, .555), float2(0, .93)); ADD(push(g, q.z - .02, .44, .008), 11) float rim = max(g - .018, -(g + .045)); ADD(max(push(rim, q.z - .02, .50, .010), .55 - q.y), 10) ADD(disc(q - float3(0, .69, .46), .078, .030, .015), 12) }
""", """
    if (id < 10.5) m = marble(p * 1.6, float3(.66, .645, .61), float3(.30, .31, .33), 1.4, .8); else if (id < 11.5) m = marble(p * 1.6 + 4, float3(.36, .40, .46), float3(.20, .22, .26), 1.4, .8); else { m = steel(lin(0x9A6A34), .24); if (p.y < .1 && (abs(p.x) < .008 || abs(abs(p.x) - .085) > .055 && abs(abs(p.x) - .085) < .063)) m.col = m.col * .3; } m.coatrough = .14;
"""),
    # A carrier bag of turquoise paper, rope handles, tissue looking out
    "Shopping": ("""
    float3 q = p + float3(0, .22, 0); float wx = .64 + .02 * q.y, wz = .30 + .015 * q.y;
    { float side = abs(q.x) - wx + .045 * (1 - abs(q.z) / .3) * smoothstep(-.4, .6, q.y); float o = max(side, abs(q.z) - wz); o = max(o, abs(q.y) - .66); float inside = max(max(side, abs(q.z) - wz) + .014, -.60 - q.y); ADD(max(o, -inside) * .85, 10) ADD(max(max(abs(max(side, abs(q.z) - wz)) - .010, abs(q.y - .60) - .055), 0.0 * q.x - .5) * .85, 11) }
    for (int k = 0; k < 2; k++) { float z = k == 0 ? -.33 : .335; float3 b = float3(q.x, q.y - .56, q.z - z); float t = min(arc2(b.xy, float2(0, .12), .27, 1.5708, 1.5708), seg2(float2(abs(b.x), b.y), float2(.27, .12), float2(.27, -.04))); ADD((wire(t, b.z, .028 + .004 * sin((b.x + b.y) * 90))) * .85, 12) ADD(length(float3(abs(b.x) - .27, b.y + .04, b.z)) - .046, 13) }
    { float a = atan2(q.z, q.x); float r = length(float2(q.x * .52, q.z)); float t = .74 + .16 * noise(float3(cos(a) * 2.6, sin(a) * 2.6, 3)) + .10 * sin(a * 5 + 1); float s = abs(r - .20 - .06 * (q.y - .5) - .030 * sin(a * 11 + q.y * 3)) - .006; ADD(max(max(s, q.y - t), .3 - q.y) * .45, 14) float s2 = abs(r - .10 - .10 * (q.y - .5) - .025 * sin(a * 9 + 2)) - .006; ADD(max(max(s2, q.y - t - .12), .3 - q.y) * .45, 14) }
""", """
    if (id < 10.5) { m = paper(p, 0x0C8C8E); m.coat = .25; m.coatrough = .4; } else if (id < 11.5) { m = paper(p, 0x086A6E); } else if (id < 12.5) { m = cloth(p, lin(0xE8DFC8)); m.col = m.col * (.75 + .25 * sin((p.x + p.y) * 90)); } else if (id < 13.5) m = steel(lin(0xDDB25C), .14); else { m = paper(p, 0xE8708A); m.glow = lin(0xE8708A) * .08; }
"""),
    # A porcelain plate, steel fork and knife
    "Food": ("""
    float3 q = tip(p, .80);
    { float r = length(q.xz); float y = .055 * smoothstep(.36, .46, r) + .035 * smoothstep(.44, .66, r); float d = max((abs(q.y - y) - .020) * .85, r - .665); ADD(smin(d, length(float2(r - .655, q.y - .088)) - .022, .02), 10) ADD(abs(length(float2(r - .36, q.y + .03))) - .025, 10) }
    { float3 e = q - float3(-.07, .045, .03); float a = atan2(e.z, e.x); float R = .365 + .035 * sin(a * 3 + .6) + .022 * sin(a * 5 + 2) + .010 * sin(a * 9); ADD(max(length(e.xz) - R, abs(e.y) - .034 + .020 * smoothstep(-.07, .0, length(e.xz) - R)) * .7 - .006, 13) ADD(egg(e - float3(-.02, .030, .0), float3(.165, .110, .165)), 14) }
    for (int i = 0; i < 2; i++) { float3 e = q - (i == 0 ? float3(.36, .115, -.20) : float3(.40, .100, .12)); e = i == 0 ? tip(e, .35) : float3(rot(e.xy, -.30), e.z); ADD(both(length(e) - .150, e.y - .035, .012), 15 + i) }
    { float3 f = (q - float3(-.87, .03, 0)) / float3(1.30, 1.4, 1.12); float bend = .05 * smoothstep(.0, -.55, f.z) - .04 * smoothstep(-.35, -.65, f.z); f.y = f.y - bend; float shaft = push(box2(float2(f.x, f.z - .28), float2(.030 + .030 * smoothstep(.1, .55, f.z), .42), .03), f.y, .018, .012);
      float head = push(box2(float2(f.x, f.z + .27), float2(.112, .130), .07), f.y, .016, .010); float x = clamp(round((f.x + .087) / .058), 0.0, 3.0) * .058 - .087; float tine = push(box2(float2(f.x - x, f.z + .50), float2(.017, .170), .012), f.y, .014, .008); ADD(min(smin(shaft, head, .06), tine) * .85, 11) }
    { float3 k = (q - float3(.87, .03, 0)) / float3(1.30, 1.4, 1.12); float grip = push(box2(float2(k.x, k.z - .38), float2(.050, .33), .045), k.y, .028, .020); float blade = both(box2(float2(k.x, k.z + .32), float2(.085, .40), .02), length(float2(k.x + .55, k.z + .12)) - .640, .05); ADD(min(push(blade, k.y, .011, .006), smin(grip, cyl((k - float3(0, 0, .06)).xzy, .035, .04, .01), .03)) * .9, 11) }
""", """
    if (id < 10.5) { float r = length(tip(p, .80).xz); m = lacquer(float3(.66, .66, .65), .03); if (abs(r - .600) < .017 || abs(r - .565) < .005) m.col = lin(0x0E3F8C); } else if (id < 12.5) m = steel(lin(0xE4E4E2), .10);
    else if (id < 13.5) { m = china(float3(.80, .79, .75)); m.coat = .7; m.coatrough = .16; float3 q = tip(p, .80) - float3(-.07, .045, .03); float a = atan2(q.z, q.x); float R = .365 + .035 * sin(a * 3 + .6) + .022 * sin(a * 5 + 2) + .010 * sin(a * 9); float k = smoothstep(-.035, .012, length(q.xz) - R + .02 * noise(p * 14)); m.col = mix(m.col, lin(0xB8742A), k * .75); }
    else if (id < 14.5) { m = china(lin(0xE88A06)); m.coatrough = .07; }
    else { float3 e = tip(p, .80) - (id < 15.5 ? float3(.36, .115, -.20) : float3(.40, .100, .12)); float3 l = id < 15.5 ? tip(e, .35) : float3(rot(e.xy, -.30), e.z); m = china(lin(0xB81A10)); m.coatrough = .05; if (l.y > .024) { float r = length(l.xz), t = atan2(l.z, l.x); m.col = lin(0xC23A22); float cell = abs(fract(t * 5 / 6.28319) - .5); if (r > .045 && r < .118 && cell < .34) { m.col = lin(0xD8562A); if (length(float2((cell - .17) * r * 2.4, r - .085)) < .016) m.col = lin(0xF0C870); } } }
"""),
    # An airliner of polished aluminum on its stand, the tail red
    "Flights": ("""
    float3 q = p - float3(0, .16, 0); q = tip(float3(rot(q.xy, .16), q.z), .42);
    { float x = clamp(q.x, -.98, .84); float r = .165 * sqrt(clamp(1 - pow(max(.0, (x - .40) / .50), 2.4), .0, 1.0)) * (1 - .80 * smoothstep(-.25, -1.05, x)); float up = .10 * smoothstep(-.3, -1.0, x); ADD((length(float3(q.x - x, q.y - up, q.z)) - r - .012) * .62, 10) }
    { float3 e = float3(q.x, q.y + .055 - .16 * abs(q.z), abs(q.z)); float2 a = rot(float2(e.x - .02, e.z), .56); ADD(push(box2(a - float2(.0, .50), float2(.165 - .10 * clamp(a.y, 0.0, 1.0), .52), .03), e.y, .022, .014) * .7, 10)
      ADD(cyl((e - float3(.12, -.085, .36)).yxz, .068, .125, .025), 11) ADD(cyl((e - float3(.215, -.085, .36)).yxz, .052, .035, .01), 12) }
    { float3 e = float3(q.x + .86, q.y - .10, abs(q.z)); float2 a = rot(float2(e.x, e.z), .52); ADD(push(box2(a - float2(0, .18), float2(.080, .20), .02), e.y, .013, .008) * .85, 10) float2 b = rot(float2(q.x + .82, q.y - .12), .50); ADD(push(box2(b - float2(0, .22), float2(.120 - .10 * clamp(b.y, 0.0, .5), .26), .025), q.z, .016, .010) * .8, 13) }
    ADD(rod(p, float3(0, .10, 0), float3(0, -.74, 0), .026), 14) ADD(cyl(p - float3(0, -.79, 0), .34, .045, .03), 12) ADD(cyl(p - float3(0, -.735, 0), .055, .02, .01), 14)
""", """
    float3 q = p - float3(0, .16, 0); q = tip(float3(rot(q.xy, .16), q.z), .42);
    if (id < 10.5) { m = steel(lin(0xD4D8DE), .13); m.glow = float3(.06, .07, .08) * smoothstep(-.2, .8, n.y); if (abs(q.z) > .10 && abs(q.z) < .19 && q.y > -.02 && abs(q.y - .045) < .020 && q.x > -.62 && q.x < .52 && abs(fract(q.x * 15) - .5) < .24) { m = black(.02); } if (q.x > .665 && q.x < .75 && q.y > .045 && q.y < .095) m = black(.02); if (abs(q.z) > .12 && abs(q.z) < .19 && abs(q.y + .015) < .013 && q.x < .75) { m = lacquer(lin(0xB3150E), .06); } }
    else if (id < 11.5) m = steel(lin(0xE2E2E0), .09); else if (id < 12.5) m = lacquer(float3(.014, .015, .020), .05); else if (id < 13.5) m = lacquer(lin(0xB3150E), .05); else m = steel(lin(0xDDB25C), .10);
"""),
    # A trolley case of ribbed aluminum, its handle pulled out, a yellow tag
    "Travel": ("""
    float3 q = p + float3(0, .26, 0);
    { float d = box(q, float3(.56, .58, .25), .085); float rib = .012 * smoothstep(-.25, .25, cos(q.x * 56)) * step(abs(q.y), .50) * step(abs(q.x), .49); ADD((d - (abs(q.z) > .20 ? rib : 0.0)) * .75, 10) }
    ADD(box(q, float3(.572, .592, .022), .02), 11) ADD(box(float3(abs(q.x) - .49, abs(q.y) - .51, abs(q.z) - .18), float3(.085, .085, .085), .065), 11)
    { float3 b = float3(abs(q.x) - .235, q.y - .86, q.z + .12); ADD(rod(b, float3(0, -.32, 0), float3(0, .24, 0), .026), 12) ADD(rod(b, float3(0, -.32, 0), float3(0, -.02, 0), .036), 12) ADD(box(q - float3(0, 1.11, -.12), float3(.285, .050, .052), .040), 13) }
    { float3 b = float3(abs(q.x) - .42, q.y + .655, abs(q.z) - .15); ADD(cyl(b.yxz, .080, .040, .015), 13) ADD(cyl(b.yxz, .045, .046, .01), 12) ADD(box(b - float3(0, .07, 0), float3(.060, .040, .050), .02), 11) }
    ADD(min(box(q - float3(0, .635, .06), float3(.15, .020, .030), .015), box(float3(abs(q.x) - .14, q.y - .605, q.z - .06), float3(.022, .03, .030), .01)), 13) ADD(box(float3(abs(q.x) - .30, q.y - .30, q.z - .265), float3(.055, .085, .022), .012), 12)
    { float3 t = q - float3(.10, .30, .335); t = float3(rot(t.xy, .22), t.z); ADD(push(max(box2(t.xy, float2(.125, .200), .035), -(length(t.xy - float2(0, .145)) - .022)), t.z, .013, .006), 14) } ADD(wire(seg2(q.xy, float2(.135, .45), float2(.11, .62)), q.z - .20 - .85 * (.60 - q.y), .012) * .7, 15)
""", """
    if (id < 10.5) { m = steel(lin(0xB9C0C8), .24); m.glow = float3(.05, .055, .065); } else if (id < 11.5) m = steel(lin(0xDCDEE0), .12); else if (id < 12.5) m = steel(lin(0xE4E4E2), .08); else if (id < 13.5) m = rubber(0x16181C); else if (id < 14.5) { m = lacquer(lin(0xE0A008), .22); m.coat = .5; } else m = rubber(0xC01810);
"""),
    # A small round car of the 1950s, our own design: mint paint, a cream roof, chrome
    "Car": ("""
    float3 q = p - float3(0, .02, 0); q = float3(rot(q.xz, .22).x, q.y, rot(q.xz, .22).y); float ax = abs(q.x);
    float body = box(q - float3(0, -.20, -.05), float3(.62, .24, .92), .22); body = smin(body, egg(float3(ax - .54, q.y + .20, q.z - .60), float3(.21, .27, .36)), .06); body = smin(body, egg(float3(ax - .55, q.y + .22, q.z + .62), float3(.21, .27, .36)), .06); body = smin(body, egg(q - float3(0, -.05, .48), float3(.40, .25, .48)), .10);
    { float arch = length(float2(abs(q.z + .01) - .61, q.y + .42)) - .215; body = max(body, -max(arch, .40 - ax)); ADD(body * .8, 10) }
    float cabin = box(q - float3(0, .27, -.16), float3(.50 - .10 * (q.y - .1), .34, .50 - .28 * (q.y - .1)), .19); ADD(max(cabin, -(q.y - .39)) * .85, 11) ADD(max(cabin + .004, q.y - .40) * .85, 10)
    { float side = both(box2(float2(q.z + .16, q.y - .26), float2(.36, .125), .07), .030 - abs(q.z + .16), .02); ADD(max(cabin - .010, max(side, .30 - ax)) * .8, 12) ADD(max(cabin - .010, max(box2(q.xy - float2(0, .26), float2(.36, .135), .08), .0 - q.z)) * .8, 12) }
    { float3 l = float3(ax - .52, q.y + .13, q.z - .90); ADD(disc(l, .135, .055, .03), 13) ADD(egg(l - float3(0, 0, .045), float3(.105, .105, .045)), 14) }
    { float3 g = q - float3(0, -.24, .915); float grid = min(abs(length(g.xy / float2(1.9, 1)) - .135) - .014, max(abs(g.y - clamp(round(g.y / .052), -1.0, 1.0) * .052) - .009, length(g.xy / float2(1.9, 1)) - .13)); ADD(push(grid, g.z - .02, .030, .010) * .8, 13) ADD(push(length(g.xy / float2(1.9, 1)) - .12, g.z, .012, .004) * .6, 15) }
    ADD(rod(float3(ax, q.yz), float3(.0, -.44, 1.00), float3(.52, -.44, .93), .050), 13) ADD(egg(float3(ax - .24, q.y + .40, q.z - 1.02), float3(.040, .085, .045)), 13) ADD(rod(q, float3(0, .175, .55), float3(0, .06, .93), .013), 13) ADD(rod(float3(ax, q.yz), float3(.632, -.12, .50), float3(.632, -.12, -.50), .012), 13)
    { float3 k = float3(ax - .53, q.y + .42, abs(q.z + .01) - .61); ADD((length(float2(length(k.yz) - .125, k.x * .9)) - .075), 15) ADD(cyl(k.yxz - float3(0, .050, 0), .105, .035, .02), 13) ADD(egg(k - float3(.085, 0, 0), float3(.03, .045, .045)), 13) }
""", """
    if (id < 10.5) m = lacquer(lin(0x3FA88C), .03); else if (id < 11.5) m = lacquer(lin(0xE2D6B8), .04); else if (id < 12.5) { m = black(.012); m.glow = float3(.02, .035, .05); } else if (id < 13.5) m = steel(lin(0xE8E8E6), .06); else if (id < 14.5) { m = enamel(float3(.80, .76, .62)); m.coat = 1; m.coatrough = .02; m.glow = float3(.16, .15, .11); } else m = rubber(0x121315);
"""),
}
