"""Real things, third part."""

HEAD = """
static Look printed(float3 p, float2 s, uint c, float n) { Look m = paper(p, c); float r = fract(s.y * n); float word = noise(float3(floor(s.x * 40), floor(s.y * n) * 7, 1)); if (r > .28 && r < .72 && word > -.32) m.col = m.col * .34; return m; }
static float2 spin(float2 p, float n, float o) { float s = 6.28319 / n; float a = atan2(p.y, p.x); return rot(p, round((a - o) / s) * s + o); }
static Look china(float3 c) { Look m; m.col = c; m.coat = 1; m.coatrough = .025; m.rough = .6; return m; }
"""

REAL = {
    # A steam engine from the corner: green paint, brass dome, red wheels
    "Train": ("""
    float3 q = p - float3(0, .02, 0); q = float3(rot(q.xz, .78).x, q.y, rot(q.xz, .78).y); float az = abs(q.z);
    ADD(cyl((q - float3(.22, .06, 0)).yxz, .285, .56, .03), 10) ADD(cyl((q - float3(.70, .06, 0)).yxz, .300, .10, .02), 11) ADD(cyl((q - float3(.815, .06, 0)).yxz, .22, .025, .02), 11) ADD(egg(q - float3(.85, .06, 0), float3(.04, .05, .05)), 12)
    for (int i = 0; i < 2; i++) { ADD(cyl((q - float3(.02 + .36 * float(i), .06, 0)).yxz, .293, .018, .006), 12) }
    { float3 c = q - float3(.68, .50, 0); ADD(max(length(c.xz) - .085 - .10 * smoothstep(.02, .24, c.y), abs(c.y) - .24) * .8, 11) ADD(cyl(c - float3(0, .22, 0), .195, .025, .015), 12) }
    ADD(egg(q - float3(.28, .37, 0), float3(.115, .15, .115)), 12) ADD(cyl(q - float3(.28, .33, 0), .125, .03, .015), 12) ADD(cyl(q - float3(-.02, .40, 0), .035, .09, .015), 12)
    { float cab_ = box(q - float3(-.56, .22, 0), float3(.27, .44, .36), .02); cab_ = max(cab_, -max(box2(q.xy - float2(-.56, .36), float2(.155, .145), .05), -1.0)); cab_ = max(cab_, -box(q - float3(-.56, .20, 0), float3(.24, .40, .33), .01)); ADD(cab_ * .9, 10) ADD(box(q - float3(-.56, .685, 0), float3(.35, .030, .44), .025), 11) }
    ADD(box(q - float3(.0, -.27, 0), float3(.86, .055, .33), .015), 13) ADD(box(q - float3(.89, -.30, 0), float3(.03, .085, .40), .015), 13) ADD(cyl(float3(q.x - .95, q.y + .29, az - .25).yxz, .062, .025, .012), 11)
    { float x = q.x < -.12 ? -.40 : .06; float3 k = float3(q.x - x, q.y + .46, az - .33); float2 e = spin(k.xy, 10, .1); float wheel = min(push(abs(length(k.xy) - .195) - .028, k.z, .04, .012), min(push(max(abs(e.y) - .013, abs(e.x - .10) - .10), k.z, .018, .006), push(length(k.xy) - .050, k.z, .05, .01))); ADD(wheel, 13) ADD(push(abs(length(k.xy) - .226) - .008, k.z, .042, .005), 14) }
    { float3 k = float3(abs(q.x - .62) - .155, q.y + .545, az - .33); float2 e = spin(k.xy, 6, .1); ADD(min(push(abs(length(k.xy) - .105) - .020, k.z, .035, .01), push(max(abs(e.y) - .013, abs(e.x - .05) - .06), k.z, .016, .005)), 13) ADD(push(abs(length(k.xy) - .130) - .006, k.z, .037, .004), 14) }
    ADD(rod(float3(q.xy, az), float3(-.44, -.54, .40), float3(.56, -.36, .40), .024), 14) ADD(cyl((float3(q.xy, az) - float3(.62, -.34, .37)).yxz, .078, .125, .02), 10)
    { float3 g = float3(q.x - .96, q.y + .50, q.z); float t = clamp((g.y + .16) / .24, 0.0, 1.0); ADD(max(max(abs(az) - .34, abs(g.y + .02) - .115), max((g.x + .02) * .8 + g.y * .5 - .03, -g.x - .10)) * .8, 13) (void) t; }
""", """
    if (id < 10.5) m = lacquer(lin(0x0A5A34), .05); else if (id < 11.5) { m = black(.16); } else if (id < 12.5) m = steel(lin(0xE2AE4A), .09); else if (id < 13.5) m = lacquer(lin(0xA8160E), .10); else m = steel(lin(0xD8D8D6), .12);
"""),
    # A kettlebell of cast iron, its handle worn bright, a ring of yellow paint
    "Fitness": ("""
    float3 q = p + float3(0, .30, 0); float ball_ = length(q * float3(1, 1.03, 1)) - .60; ball_ = both(ball_, -q.y - .52, .05);
    { float2 a = float2(abs(q.x), q.y); float2 c = float2(clamp(a.x, 0.0, .20), 0); float t = min(arc2(a, float2(.13, .82), .24, .785, .785), seg2(a, float2(0, 1.06), float2(.13, 1.06))); t = min(t, seg2(a, float2(.37, .82), float2(.385, .40))); float grip = wire(t, q.z, .082); ADD(smin(ball_, grip, .06) * .9, 10) (void) c; }
    ADD(disc(q - float3(0, .02, .555), .27, .050, .02), 11) ADD(disc(q - float3(0, .02, .59), .225, .030, .008), 12)
""", """
    float3 q = p + float3(0, .30, 0);
    if (id < 10.5) { m.col = float3(.035, .038, .044); m.rough = .75; m.coat = .5; m.coatrough = .32; m.bs = 26; m.bh = .0045; float worn = smoothstep(.90, 1.06, q.y + .05 * noise(p * 7)); if (worn > .4) { m = steel(lin(0xB9BABC), .22); m.bs = 26; m.bh = .0012; } }
    else if (id < 11.5) m = lacquer(lin(0xE2A406), .14); else { m = lacquer(float3(.020, .021, .025), .2); float2 s = (q.xy - float2(0, .02)) / .20; if (min(num(s + float2(.32, 0), 1), num(s - float2(.24, 0), 6)) < .085) m.col = lin(0xE2A406); }
"""),
    # A folded newspaper with grey print and one picture
    "News": ("""
    float3 q = tip(p, .25); q = float3(rot(q.xy, .06), q.z);
    for (int i = 0; i < 4; i++) { float t = float(i); float3 b = q - float3(.010 * sin(t * 3), .012 * cos(t * 2), -.10 + .052 * t); float o = box2(b.xy, float2(.74, .92 - .008 * t), .012); ADD(push(o, b.z - .012 * sin(b.x * 3 + t), .017, .012) * .9, 10) }
    ADD(max(length(float2(q.y + .905, (q.z + .02) * .85)) - .098, abs(q.x) - .735) * .9, 10)
""", """
    float3 q = tip(p, .25); q = float3(rot(q.xy, .06), q.z); float2 s = q.xy; m = paper(p, 0xD9D5CA);
    if (n.z > .5 && q.y > -.80) { if (s.y > .80) { if (s.y < .815 && abs(s.x) < .66) m.col = float3(.05); }
      else if (s.y > .60) { float x = s.x / .125; float k = fract(x) - .5; int g = int(floor(x) + 40) % 5; float2 e = float2(k * .125, s.y - .70); float d = g == 0 ? abs(box2(e, float2(.036, .058), .03)) : g == 1 ? min(abs(e.x + .03), abs(e.x - .03) + max(.0, abs(e.y) - .06)) : g == 2 ? min(abs(e.y), abs(e.x)) : g == 3 ? abs(length(e) - .045) : min(abs(e.y - .040), abs(e.y + .040)); if (abs(s.x) < .62 && abs(e.y) < .068 && abs(e.x) < .052 && d < .013) m.col = float3(.035); }
      else if (s.y > .565) { if (s.y < .575 && abs(s.x) < .66) m.col = float3(.05); }
      else if (s.x > -.66 && s.x < .10 && s.y > .00 && s.y < .52) { float2 e = s - float2(-.28, .20); float hill = -.02 + .10 * sin(e.x * 7 + 1) + .03 * sin(e.x * 19); m.col = mix(lin(0x5A9CC4), lin(0xE7C99A), smoothstep(.28, .0, e.y)); if (e.y < hill) m.col = lin(0x3E6B45); if (e.y < hill - .09) m.col = lin(0x27482F); if (length(e - float2(.20, .21)) < .055) m.col = lin(0xE88A1A); if (box2(s - float2(-.28, .26), float2(.38, .26), 0) > -.012) m.col = float3(.05); m.col = m.col * .9; }
      else { float c = fract((s.x + .66) / .455); float2 e = float2(c, s.y); if (c > .04 && c < .90 && abs(s.x) < .67 && s.y > -.84 && (s.x > .14 || s.y < -.05)) { if (s.x > .14 && s.y > .40) { if (fract(s.y * 15) > .35 && c > .10 && c < .84) m.col = float3(.06); } else m = printed(p, e, 0xD9D5CA, 26); } } }
"""),
    # Three cloth books in a stack, gold on their backs, a ribbon
    "Books": ("""
    for (int i = 0; i < 3; i++) { float3 q = p - float3(i == 1 ? -.06 : .03, -.52 + .47 * float(i), 0); float a = i == 0 ? -.10 : i == 1 ? .16 : -.04; q = float3(rot(q.xz, a).x, q.y, rot(q.xz, a).y); float hh = i == 1 ? .185 : .215; float ww = i == 2 ? .78 : i == 1 ? .84 : .90;
      ADD(box(float3(q.x, abs(q.y) - hh + .018, q.z), float3(ww, .024, .60), .014), 10 + i) ADD(max(abs(length(float2(q.z - .53 + .30, q.y) * float2(1, .0) + float2(0, 0)) - 9) * 0.0 + box(q - float3(0, 0, .585), float3(ww, hh + .005, .028), .024), -9.0), 10 + i)
      ADD(box(q - float3(0, 0, -.03), float3(ww - .035, hh - .025, .575), .006), 13)
      ADD(box(float3(abs(abs(q.x) - ww * .62) - .045, q.y, q.z - .600), float3(.010, hh + .010, .018), .006), 14) ADD(box(q - float3(0, 0, .604), float3(ww * .34, .030, .014), .01), 14) }
    { float3 q = p - float3(.03, .42, 0); q = float3(rot(q.xz, -.04).x, q.y, rot(q.xz, -.04).y); float3 b = q - float3(-.40, .0, .0); (void) b; }
    { float3 r = p - float3(-.80, .30, .10); float s = abs(r.x + .02 * sin(r.y * 9)) - .010; ADD(max(max(s, abs(r.z) - .045), max(r.y - .10, -r.y - .42 + .05 * (1 - abs(r.z) / .045))) * .8, 15) }
""", """
    if (id < 12.5) { m = cloth(p, lin(id < 10.5 ? 0x123F7A : id < 11.5 ? 0xD99A0C : 0xA81E3A)); float g = sin(p.x * 260) * sin((p.y + p.z) * 260); m.col = m.col * (1 + .20 * g); } else if (id < 13.5) { m = paper(p, 0xE8DFC8); m.col = m.col * (.80 + .20 * sin(p.y * 330)); } else if (id < 14.5) m = steel(lin(0xE2B45C), .18); else { m = velvet(p * 3, lin(0x1C8A6A)); m.bh = 0; }
"""),
    # A cassette: clear shell with a blue tint, two reels, a paper label
    "Recorder": ("""
    float3 q = p; float2 r = float2(abs(q.x) - .40, q.y + .02);
    { float o = box2(q.xy, float2(1.0, .64), .06); float d = push(o, q.z, .115, .025); d = max(d, -(length(r) - .115)); d = max(d, -max(push(o + .045, q.z, .080, .01), -(length(r) - .15))); ADD(d, 20) }
    ADD(push(max(box2(q.xy - float2(0, .06), float2(.88, .46), .05), -box2(q.xy + float2(0, .02), float2(.62, .155), .14)), q.z - .120, .008, .003), 11)
    { float2 e = spin(r, 6, 0); float hub = max(abs(length(r) - .135) - .030, 0.0) ; ADD(push(min(max(length(r) - .165, -(length(r) - .105)), max(abs(e.y) - .016, abs(e.x - .090) - .030)), q.z, .085, .008), 12) (void) hub; ADD(push(max(length(r) - (q.x < 0 ? .33 : .22), -(length(r) - .165)), q.z, .050, .006), 13) }
    { float2 a = float2(abs(q.x) - .85, abs(q.y) - .53); ADD(disc(float3(a, q.z - .115), .040, .012, .006), 14) }
    ADD(push(box2(q.xy + float2(0, .56), float2(.56 - .16 * (q.y + .56), .095), .02), q.z, .132, .012), 15) ADD(rod(float3(abs(q.x), q.yz), float3(.60, -.20, 0), float3(.86, -.52, 0), .010), 13) ADD(cyl((float3(abs(q.x) - .86, q.y + .50, q.z)).xzy, .055, .06, .01), 14)
""", """
    if (id > 19.5) { m = glassy(float3(.62, .84, .95)); } else if (id < 11.5) { m = paper(p, 0xEFE6D0); float2 s = p.xy; if (s.y > .30) { m.col = lin(0xD8481C); if (abs(s.y - .405) < .030 && abs(s.x) < .70) m.col = lin(0xEFE6D0); } if (s.y < -.18) { m.col = lin(0xE9A21A); if (s.y < -.27) m.col = lin(0x1E7F86); } }
    else if (id < 12.5) m = lacquer(float3(.78, .76, .70), .12); else if (id < 13.5) { m.col = float3(.045, .022, .014); m.coat = 1; m.coatrough = .16 + .08 * sin(length(float2(abs(p.x) - .40, p.y + .02)) * 700); } else if (id < 14.5) m = steel(lin(0xDCDCD8), .12); else { m = lacquer(lin(0x9CC4D2), .10); }
"""),
    # A studio microphone in its spring holder, on a round foot
    "Podcasts": ("""
    float3 q = p - float3(0, .24, .04); q = float3(rot(q.xy, -.14), q.z);
    { float d = max(length(q.xz) - .245, abs(q.y - .20) - .16); d = smin(d, length(q - float3(0, .36, 0)) - .245, .02); ADD(d, 10) } ADD(cyl(q - float3(0, .03, 0), .262, .030, .015), 11) ADD(max(abs(length(q.xz) - .250) - .014, max(abs(q.z) - .016, abs(q.y - .20) - .20)) * .9, 11) ADD(wire(abs(length(float2(q.x, q.y - .36)) - .250), q.z, .016) + max(0.0, .30 - q.y), 11)
    ADD(cyl(q - float3(0, -.27, 0), .235 - .03 * smoothstep(-.35, -.56, q.y), .29, .03), 12) ADD(cyl(q - float3(0, -.57, 0), .11, .05, .02), 11) ADD(disc(q - float3(0, -.16, .225), .055, .025, .012), 13)
    for (int i = 0; i < 2; i++) { ADD(length(float2(length(q.xz) - .43, q.y + (i == 0 ? .08 : .46))) - .028, 11) }
    { float a = atan2(q.z, q.x), s = 6.28319 / 8; float k = round(a / s); float2 e = rot(q.xz, k * s); float zig = (fmod(k + 16, 2) < .5 ? 1.0 : -1.0); ADD(rod(float3(e.x, q.y, e.y), float3(.42, -.08, .0), float3(.23, -.27 + .10 * zig, .0), .012), 14) ADD(rod(float3(e.x, q.y, e.y), float3(.42, -.46, .0), float3(.23, -.27 + .10 * zig, .0), .012), 14) ADD(max(abs(length(q.xz) - .43) - .012, max(abs(e.y) - .020, abs(q.y + .27) - .20)), 11) }
    { float3 f = p - float3(.10, 0, .04); ADD(rod(f, float3(.0, -.88, 0), float3(.0, -.48, 0), .034), 11) ADD(rod(f, float3(0, -.48, 0), float3(-.10, -.28, .0), .030), 11) ADD(cyl(f - float3(0, -.91, 0), .40, .045, .03), 12) ADD(length(f - float3(0, -.48, 0)) - .055, 13) }
""", """
    float3 q = p - float3(0, .24, .04); q = float3(rot(q.xy, -.14), q.z);
    if (id < 10.5) { float a = atan2(q.z, q.x); float2 g = float2(a * 14, q.y * 56); float hole = length(float2(fract(g.x + .5 * step(.5, fract(g.y * .5))) - .5, fract(g.y) - .5)); m = steel(lin(0xD8D8D4), .16); if (hole < .34) { m = black(.4); } }
    else if (id < 11.5) m = steel(lin(0xE0E0DC), .10); else if (id < 12.5) { m = lacquer(lin(0x5C1A7A), .12); m.coat = .8; } else if (id < 13.5) m = steel(lin(0xE2B45C), .10); else m = rubber(0xC01A10);
"""),
    # A table radio: ivory bakelite, woven cloth, a glass scale with light behind it
    "Radio": ("""
    float3 q = p;
    { float o = box2(q.xy, float2(.98, .60), .26); float d = push(o, q.z, .30, .10); d = max(d, -push(box2(q.xy - float2(-.34, .04), float2(.46, .38), .16), q.z - .31, .06, .01)); ADD(d, 10) }
    ADD(push(box2(q.xy - float2(-.34, .04), float2(.47, .39), .16), q.z - .22, .035, .01), 11) { float x = clamp(round((q.x + .34) / .155), -2.0, 2.0); ADD(push(max(abs(q.x + .34 - x * .155) - .014, box2(q.xy - float2(-.34, .04), float2(.46, .38), .16)), q.z - .285, .022, .010), 12) }
    ADD(push(abs(length((q.xy - float2(.50, .14))) - .285) - .020, q.z - .305, .022, .012), 12) ADD(disc(q - float3(.50, .14, .30), .27, .010, .004), 13) { float2 e = rot(q.xy - float2(.50, .14), -.75); ADD(push(max(abs(e.x) - .009, abs(e.y - .09) - .13), q.z - .325, .006, .002), 14) } ADD(disc(q - float3(.50, .14, .335), .045, .025, .012), 12)
    { float3 k = float3(abs(q.x - .50) - .165, q.y + .335, q.z - .335); ADD(disc(k, .100 + .005 * cos(atan2(k.y, k.x) * 16), .055, .018) * .9, 15) ADD(disc(k - float3(0, 0, .055), .060, .010, .005), 12) }
    ADD(box(float3(abs(q.x) - .62, q.y + .635, q.z), float3(.11, .045, .22), .02), 15)
""", """
    if (id < 10.5) { m = bakelite(p, 0xD9BE8A); m.coatrough = .06; } else if (id < 11.5) { m = cloth(p, lin(0x9E3A1C)); float g = sin(p.x * 120) * sin(p.y * 120); m.col = mix(m.col, lin(0xD8A050), smoothstep(-.2, .6, g) * .6); } else if (id < 12.5) m = steel(lin(0xE2B45C), .12);
    else if (id < 13.5) { float2 e = p.xy - float2(.50, .14); float r = length(e), a = atan2(e.y, e.x); m = black(.03); m.glow = lin(0xFFC46A) * (.95 - 1.6 * r); float t = abs(fract(a * 40 / 6.28319) - .5); if (r > .205 && r < .235 && t < .13) m.glow = float3(.02); float t2 = abs(fract(a * 10 / 6.28319) - .5); if (r > .17 && r < .235 && t2 < .055) m.glow = float3(.02); if (abs(r - .15) < .004 || abs(r - .24) < .003) m.glow = float3(.05, .02, .01); }
    else if (id < 14.5) m = lacquer(lin(0xB3150E), .08); else m = bakelite(p, 0x3A1A10);
"""),
    # A television on four thin legs: orange lacquer, curved glass that mirrors the room
    "TV": ("""
    float3 q = p - float3(0, .16, 0);
    { float d = box(q, float3(.96, .62, .34), .12); d = max(d, -push(box2(q.xy - float2(-.18, 0), float2(.68, .50), .17), q.z - .35, .055, .012)); d = max(d, -push(box2(q.xy - float2(.735, 0), float2(.165, .50), .07), q.z - .35, .030, .008)); ADD(d, 10) }
    ADD(push(box2(q.xy - float2(-.18, 0), float2(.68, .50), .17), q.z - .285, .015, .005), 11) { float2 e = q.xy - float2(-.18, 0); ADD(push(box2(e, float2(.60, .43), .16), q.z - .255 - .085 * (1 - dot(e, e) * 1.6), .06, .05) * .75, 12) ADD(push(abs(box2(e, float2(.625, .452), .17)) - .020, q.z - .315, .030, .012), 13) }
    ADD(push(box2(q.xy - float2(.735, 0), float2(.16, .49), .07), q.z - .325, .008, .003), 11) for (int i = 0; i < 2; i++) { float3 k = q - float3(.735, .33 - .26 * float(i), .375); ADD(disc(k, .095 + .004 * cos(atan2(k.y, k.x) * 18), .050, .015) * .9, 13) ADD(box(k - float3(0, .045, .052), float3(.009, .030, .006), .003), 15) }
    ADD(push(max(box2(q.xy - float2(.735, -.27), float2(.115, .165), .03), abs(fract(q.y * 21) - .5) / 21 - .012), q.z - .338, .010, .004), 13)
    { float3 l = float3(abs(q.x) - .62, q.y + .62, abs(q.z) - .18); ADD(rod(l, float3(0, .03, 0), float3(.17, -.40, .09), .036 - .016 * clamp(-l.y / .4, 0.0, 1.0)) * .9, 14) ADD(length(l - float3(.17, -.41, .09)) - .032, 13) }
    ADD(rod(q, float3(-.05, .60, -.05), float3(-.42, 1.08, -.05), .011), 13) ADD(rod(q, float3(.05, .60, -.05), float3(.36, 1.10, -.05), .011), 13) ADD(length(q - float3(-.42, 1.08, -.05)) - .028, 13) ADD(length(q - float3(.36, 1.10, -.05)) - .028, 13) ADD(egg(q - float3(0, .62, -.05), float3(.15, .06, .11)), 15)
""", """
    if (id < 10.5) m = lacquer(lin(0xD9560A), .035); else if (id < 11.5) m = lacquer(lin(0xE4D8BC), .12); else if (id < 12.5) { m = black(.012); m.col = float3(.010, .016, .017); float2 e = p.xy - float2(-.18, .16); m.glow = float3(.018, .040, .042) * (1 - dot(e, e)) + float3(.10, .13, .14) * smoothstep(.02, -.02, box2(rot(e - float2(-.27, .17), .12), float2(.15, .11), .03)); }
    else if (id < 13.5) m = steel(lin(0xE4E2DC), .10); else if (id < 14.5) m = timber(p.yxz * 1.6, 0x9A6233, 0x5E3517); else m = black(.15);
"""),
    # Two letter blocks, "A" and a Chinese sign, set in relief
    "Translate": ("""
    { float3 q = p - float3(-.36, -.28, .10); q = float3(rot(q.xz, .22).x, q.y, rot(q.xz, .22).y); ADD(box(q, float3(.53, .53, .46), .06), 10) ADD(push(abs(box2(q.xy, float2(.44, .44), .05)) - .022, q.z - .465, .022, .010), 11) float2 e = float2(abs(q.x), q.y); float d = min(seg2(e, float2(.0, .29), float2(.22, -.28)), seg2(e, float2(0, -.09), float2(.13, -.09))) - .058; ADD(push(d, q.z - .465, .034, .012), 11) }
    { float3 q = p - float3(.42, .32, -.16); q = float3(rot(q.xz, -.20).x, q.y, rot(q.xz, -.20).y); ADD(box(q, float3(.50, .50, .44), .06), 12) ADD(push(abs(box2(q.xy, float2(.41, .41), .05)) - .022, q.z - .445, .022, .010), 13)
      float2 e = q.xy; float d = seg2(e, float2(-.045, .30), float2(.035, .225)) - .045; d = min(d, seg2(e, float2(-.27, .130), float2(.27, .130)) - .040); { float2 a = float2(abs(e.x), e.y); d = min(d, min(seg2(float2(e.x, e.y), float2(.13, .12), float2(.02, -.09)), seg2(e, float2(.02, -.09), float2(-.26, -.31))) - .040); d = min(d, min(seg2(e, float2(-.13, .12), float2(-.02, -.09)), seg2(e, float2(-.02, -.09), float2(.26, -.31))) - .040); (void) a; } ADD(push(d, q.z - .445, .034, .012), 13) }
""", """
    if (id < 10.5) { m = timber(p.yxz * 1.3, 0xDDB884, 0xBE9058); m.coat = .3; } else if (id < 11.5) m = lacquer(lin(0xB81A10), .10); else if (id < 12.5) { m = timber(p.yxz * 1.3 + 5, 0xDDB884, 0xBE9058); m.coat = .3; } else m = lacquer(lin(0x0E4C94), .10);
"""),
    # A graduation cap: dark blue felt, a golden tassel of silk
    "School": ("""
    float3 q = tip(p - float3(0, .12, 0), .50); float3 b = float3(rot(q.xz, .785).x, q.y, rot(q.xz, .785).y);
    ADD(box(b - float3(0, .16, 0), float3(.74, .026, .74), .020), 10) { float3 c = q + float3(0, .14, 0); ADD(max(length(c.xz) - .48 - .05 * c.y, abs(c.y) - .28) * .95, 10) ADD(max(abs(length(c.xz) - .47) - .016, abs(c.y + .235) - .050), 11) }
    ADD(egg(q - float3(0, .20, 0), float3(.065, .035, .065)), 11)
    { float3 a = float3(0, .21, 0), e = float3(-.60, .20, .52), f = float3(-.72, .14, .62); float3 d = float3(f.x, -.34, f.z); ADD(rod(q, a, e, .020), 12) ADD(rod(q, e, f, .020), 12) ADD(rod(q, f, d, .020), 12) float3 t = q - d; ADD(length(t) - .055, 12) ADD(cyl(t + float3(0, .070, 0), .060, .020, .01), 12) float a2 = atan2(t.z, t.x); ADD(max(length(t.xz) - .062 - .06 * clamp(-t.y - .08, 0.0, .5) - .006 * sin(a2 * 14), abs(t.y + .24) - .165 - .008 * sin(a2 * 9)) * .8, 12) }
""", """
    if (id < 10.5) { m = velvet(p * 2, lin(0x14306A), .5); m.bs = 60; m.bh = .0012; } else if (id < 11.5) m = steel(lin(0xE2B45C), .16); else { m.col = lin(0xE0A21A) * (.75 + .25 * sin(atan2(p.z, p.x) * 60 + p.x * 160)); m.rough = .6; m.coat = .5; m.coatrough = .3; }
"""),
}
