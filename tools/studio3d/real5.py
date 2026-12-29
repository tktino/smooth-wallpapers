"""Real things, fifth part."""

HEAD = """
static float puff(float3 p) { float d = length(p - float3(0, .02, 0)) - .23; d = smin(d, length(p - float3(-.24, -.05, .02)) - .165, .06); d = smin(d, length(p - float3(.25, -.04, .0)) - .175, .06); d = smin(d, length(p - float3(.12, .13, .03)) - .15, .05); d = smin(d, length(p - float3(-.12, .10, .06)) - .14, .05); return both(d, -p.y - .15, .06); }
static float leaf(float3 p, float a, float lean, float L, float W) { float3 q = float3(rot(p.xz, a).x, p.y, rot(p.xz, a).y); float R = L * 1.15; float2 c = float2(R, 0); float2 v = float2(q.x, q.y) - c; float r = length(v); float t = atan2(v.y, -v.x) * R; float bend = r - R; (void) lean; float s = t / L; float wide = W * sqrt(max(.0, sin(3.14159 * clamp((s - .28) / .74, 0.0, 1.0)))) * (1 - .25 * s); float body = max(max(abs(q.z) - wide, abs(bend + .16 * abs(q.z)) - .012), max(t - L, .28 * L - t)); float stem = max(length(float2(bend, q.z)) - .018, max(t - .5 * L, -t)); return min(body, stem) * .62; }
static float3 mask_(float3 p) { float3 q = p - float3(.0, .02, .41); q = float3(rot(q.xy, .16), q.z); return q / 1.42; }
"""

REAL = {
    # A small cotton cloud under a glass bell
    "Cloud": ("""
    float3 q = p + float3(0, .10, 0); float r = length(q.xz);
    ADD(cyl(q + float3(0, .74, 0), .86, .065, .03), 10) ADD(cyl(q + float3(0, .65, 0), .79, .035, .02), 10)
    { float y = max(q.y - .14, 0.0); float shell = abs(length(float3(q.x, y, q.z)) - .735) - .006; ADD(max(shell, -q.y - .62), 20) } ADD(length(q - float3(0, .91, 0)) - .062, 20) ADD(length(float2(r - .740, q.y + .60)) - .022, 11)
    { float3 c = q - float3(0, .16, 0); ADD((puff(c / 1.72) * 1.72 - .012 * fbm(c * 6)) * .8, 12) } ADD(rod(q, float3(0, -.62, 0), float3(0, .0, 0), .014), 11)
    for (int i = 0; i < 5; i++) { float t = float(i) - 2; ADD(egg(q - float3(.19 * t, -.27 - .13 * fmod(t + 4, 2) , .06 * sin(t * 2)), float3(.046, .074, .046)), 13) }
""", """
    if (id > 19.5) m = glassy(float3(.52, .80, 1)); else if (id < 10.5) m = lacquer(lin(0xB8842A), .07); else if (id < 11.5) m = steel(lin(0xE2B45C), .12); else if (id < 12.5) { float low = smoothstep(.40, -.90, n.y) * .38 + smoothstep(.24, -.20, p.y) * .72; low = clamp(low, 0.0, 1.0); m.col = mix(float3(.93, .94, .95), float3(.20, .31, .47), low) * (1 + .05 * fbm(p * 14)); m.glow = mix(float3(.55, .56, .57), float3(.045, .075, .125), low); m.rough = 1; m.sheen = float3(.16); m.bs = 46; m.bh = .006; } else { m = lacquer(lin(0x1E78C8), .03); }
"""),
    # A narrow brick house from the corner, slate roof, lit windows
    "Home": ("""
    float3 q = p + float3(0, .10, 0); q = float3(rot(q.xz, .62).x, q.y, rot(q.xz, .62).y); float ax = abs(q.x);
    { float wall = max(max(ax - .44, abs(q.z) - .50), max(-q.y - .74, (q.y - .32) * .72 + (ax - .44) * .70)); float open_ = 9; float2 g = float2(ax - .20, q.y > -.02 ? q.y - .20 : q.y + .36); open_ = push(box2(q.y > -.02 ? g : float2(q.x + .20, q.y + .32), float2(.105, .150), .01), q.z - .50, .06, .005); open_ = min(open_, push(box2(q.xy - float2(.18, -.46), float2(.125, .27), .01), q.z - .50, .06, .005)); float2 s = float2(abs(q.z) - .24, q.y > -.02 ? q.y - .16 : q.y + .32); open_ = min(open_, max(box2(s, float2(.105, .150), .01), abs(ax - .44) - .06)); ADD(max(wall, -open_), 10)
      ADD(max(max(ax - .40, abs(q.z) - .455), max(-q.y - .72, q.y - .34)), 11) ADD(push(box2(q.xy - float2(.18, -.46), float2(.125, .27), .01), q.z - .470, .015, .005), 12) ADD(length(q - float3(.09, -.48, .497)) - .018, 13)
      float2 f = q.y > -.02 ? g : float2(q.x + .20, q.y + .32); float bar = max(box2(f, float2(.108, .153), .01), -min(box2(float2(abs(f.x) - .050, abs(f.y) - .073), float2(.038, .061), .004), 9.0)); ADD(push(bar, q.z - .478, .012, .003), 14) ADD(push(box2(f + float2(0, .168), float2(.135, .020), .005), q.z - .51, .035, .008), 14)
      float bar2 = max(box2(s, float2(.108, .153), .01), -box2(float2(abs(s.x) - .050, abs(s.y) - .073), float2(.038, .061), .004)); ADD(max(bar2, abs(ax - .418) - .012), 14) ADD(box(float3(ax - .45, s.y + .168, s.x), float3(.035, .020, .135), .006), 14) }
    { float2 a = float2(ax, q.y - .755); float2 e = float2(a.x * .72 - a.y * .695, a.x * .695 + a.y * .72); float step_ = fract(e.x / .105) * .016; ADD(max(max(abs(e.y - .015 - .0 + step_ - .008) - .028, max(e.x - .70, -a.x)), abs(q.z) - .57) * .85, 15) ADD(cyl(float3(q.x, q.z, q.y - .785).xyz, .038, .57, .01), 15) }
    ADD(box(q - float3(-.25, .74, -.18), float3(.095, .24, .095), .01), 10) ADD(box(q - float3(-.25, .985, -.18), float3(.120, .025, .120), .01), 14) ADD(cyl(q - float3(-.25, 1.04, -.18), .050, .055, .01), 16)
    ADD(box(q + float3(0, .765, -.04), float3(.55, .035, .66), .01), 17) ADD(box(q - float3(.18, -.715, .60), float3(.17, .030, .09), .01), 14)
""", """
    float3 q = p + float3(0, .10, 0); q = float3(rot(q.xz, .62).x, q.y, rot(q.xz, .62).y);
    if (id < 10.5) { float3 nn = float3(rot(n.xz, .62).x, n.y, rot(n.xz, .62).y); float u2 = abs(nn.z) > abs(nn.x) ? q.x : q.z; float row = floor(q.y / .062); float2 b = float2(fract(u2 / .150 + .5 * fmod(row + 40, 2)) , fract(q.y / .062)); m.col = lin(0x9A3420) * (.80 + .42 * noise(float3(floor(u2 / .150 + .5 * fmod(row + 40, 2)) * 3.1, row * 2.3, 1))); m.rough = 1; m.bs = 40; m.bh = .003; if (b.x < .07 || b.y < .15) m.col = lin(0xCDBFA8) * .8; }
    else if (id < 11.5) { m = black(.03); m.glow = lin(0xFFC25A) * (1.0 + .25 * noise(q * 5)); } else if (id < 12.5) { m = lacquer(lin(0x0F5A46), .08); float2 d = abs(q.xy - float2(.18, -.46)); if (abs(box2(float2(d.x, abs(d.y - .125)), float2(.075, .085), .005)) < .006) m.col = m.col * .35; } else if (id < 13.5) m = steel(lin(0xE2B45C), .1); else if (id < 14.5) m = lacquer(float3(.74, .73, .69), .25);
    else if (id < 15.5) { m.col = lin(0x3A4656) * (.75 + .5 * noise(float3(floor(q.z / .11) * 2.7, floor(q.y / .075) * 3.3, 2))); m.rough = .7; m.coat = .35; m.coatrough = .35; if (fract(q.z / .11 + .5 * fmod(floor(q.y / .075) + 40, 2)) < .06) m.col = m.col * .35; } else if (id < 16.5) m.col = lin(0xB05A34); else { m.col = lin(0x8E9096) * (1 + .1 * noise(p * 30)); m.rough = .9; }
"""),
    # Two turned figures, painted, without faces
    "People": ("""
    for (int i = 0; i < 2; i++) { float3 q = i == 0 ? p - float3(-.36, .06, -.16) : p - float3(.36, -.12, .16); float s = i == 0 ? 1.06 : .92; q = q / s; float r = length(q.xz); float y = q.y; float R = .37 - .16 * smoothstep(-.62, .10, y) + .015 * sin(y * 9); float body = both(r - R, abs(y + .34) - .50, .09); body = smin(body, cyl(q - float3(0, .17, 0), .165, .03, .03), .03); ADD(body * s * .85, 10 + 2 * i) ADD((length(q - float3(0, .50, 0)) - .295) * s, 11 + 2 * i) ADD(length(float2(r - .165, y - .205)) * s - .020 * s, 14) }
""", """
    if (id > 13.5) m = steel(lin(0xE2B45C), .12); else if (id > 10.5 && id < 11.5) { m = timber(p * 1.4, 0xE2BE8A, 0xC4965C); m.coat = .7; m.coatrough = .1; } else if (id > 12.5) { m = timber(p * 1.4 + 3, 0x8A5632, 0x5A3218); m.coat = .7; m.coatrough = .1; } else { bool one = id < 11; m = lacquer(lin(one ? 0x0F6A78 : 0xD8481A), .07); float y = one ? (p.y - .06) / 1.06 : (p.y + .12) / .92; if (abs(y + .52) < .045) m.col = float3(.76, .73, .65); }
"""),
    # A collar laid in a ring, a brass bell and a round tag
    "Pets": ("""
    float3 q = tip(p - float3(0, .22, 0), .62); float r = length(q.xz / float2(1, .80)); float a = atan2(q.z / .8, q.x);
    ADD(max(abs(r - .78) - .030, abs(q.y) - .125) * .72 - .010, 10)
    { float k = 6.28319 / 26; float e = (a - round(a / k) * k) * .74; ADD(length(float3(e, abs(q.y) - .100, r - .815)) - .012, 11) }
    { float3 b = float3(rot(q.xz / float2(1, .8), 2.35).x, q.y, rot(q.xz / float2(1, .8), 2.35).y); float3 c = b - float3(.80, 0, 0); float o = box2(c.zy, float2(.135, .185), .04); ADD(max(max(o, -(o + .042)), abs(c.x - .03) - .030) * .75, 12) ADD(rod(c, float3(.06, 0, -.02), float3(.05, 0, .14), .018) * .75, 12) ADD(max(box2(c.zy - float2(-.25, 0), float2(.032, .150), .02), abs(c.x) - .055) * .75, 10) }
    { float3 f = p - float3(-.17, -.52, .60); ADD(wire(abs(length(f.xy - float2(0, .17)) - .060), f.z, .016), 12) float d = length(f + float3(0, .06, 0)) - .185; d = max(d, -max(abs(f.z) - .018, f.y + .06)); d = max(d, -(length(float2(abs(f.x) - .10, length(float2(0, f.y + .10)))) - .035)); ADD(d * .9, 13) ADD(length(float2(length(f.xz) - .184, f.y + .045)) - .016, 13) }
    { float3 f = p - float3(.25, -.52, .58); f = float3(rot(f.xy, .12), f.z); ADD(wire(abs(length(f.zy - float2(0, .17)) - .060), f.x, .016), 12) ADD(max(disc(f + float3(0, .06, 0), .195, .020, .010), -(length(f.xy - float2(0, .095)) - .022)), 14) ADD(disc(f - float3(0, -.06, .014), .155, .012, .004), 15) }
""", """
    if (id < 10.5) { m = leather(p * 2.6, 0xC21E1A); m.coat = .7; } else if (id < 11.5) m = lacquer(float3(.78, .74, .64), .4); else if (id < 12.5) m = steel(lin(0xE4E4E0), .09); else if (id < 13.5) { m = steel(lin(0xE8B64C), .08); m.glow = lin(0xE8B64C) * .06; } else if (id < 14.5) m = steel(lin(0xE4E4E0), .10);
    else { m = enamel(lin(0x0E62A8)); m.coatrough = .04; float2 f = rot(p.xy - float2(.25, -.52), .12) + float2(0, .06); float2 b = float2(abs(f.x), abs(f.y)); float bone = min(box2(f, float2(.055, .020), .005), length(b - float2(.062, .021)) - .027); if (bone < 0) m.col = float3(.80, .78, .72); }
"""),
    # A green plant with large leaves in a terracotta pot
    "Plants": ("""
    float3 q = p + float3(0, .58, 0); float r = length(q.xz);
    { float d = both(r - .33 - .20 * (q.y + .36) * .55, abs(q.y + .03) - .33, .02); d = min(d, both(r - .455, abs(q.y - .27) - .075, .02)); d = max(d, -both(r - .385, .20 - q.y, .01)); ADD(d * .9, 10) } ADD(cyl(q - float3(0, .24, 0), .39, .03, .01) - .018 * noise(q * 22), 11) ADD(cyl(q + float3(0, .385, 0), .43, .030, .02), 10)
    for (int i = 0; i < 9; i++) { float t = float(i); float L = i < 5 ? .98 - .04 * t : 1.18 + .04 * t; float a = i < 5 ? t * 1.2566 + .35 : (t - 5) * 1.5708 + .9; ADD(leaf((q - float3(.03 * cos(a), .22, .03 * sin(a))) , a, 0, L, i < 5 ? .185 : .175), 12 + (i & 1)) }
""", """
    if (id < 10.5) { m.col = lin(0xB4532A) * (1 + .12 * fbm(p * 6)); m.rough = .95; m.bs = 40; m.bh = .002; m.coat = .08; m.coatrough = .6; } else if (id < 11.5) { m.col = lin(0x2A1A10) * (.7 + .6 * noise(p * 40)); m.rough = 1; m.bs = 34; m.bh = .02; } else { m.col = lin(id < 12.5 ? 0x1C6A2C : 0x2E8434) * (1 + .20 * noise(p * 6)); m.coat = .75; m.coatrough = .20; m.rough = .6; m.bs = 18; m.bh = .002; }
"""),
    # A linen pillow with a silk sleep mask on it
    "Sleep": ("""
    float3 q = tip(p, -.10); q = float3(rot(q.xy, .10), q.z); float2 a = abs(q.xy) / float2(.98, .74);
    { float edge = max(a.x + .06 * (1 - a.y * a.y) * 1.0, a.y + .07 * (1 - a.x * a.x)); float fat = .40 * pow(max(.0, (1.0 - pow(a.x, 3.2)) * (1.0 - pow(a.y, 3.2))), .55); float wr = .018 * sin(atan2(q.y, q.x) * 22) * smoothstep(.45, .95, max(a.x, a.y)) ; ADD(max((abs(q.z) - fat - wr - .012) * .52, (edge - 1.0) * .60), 10) }
    { float3 e = mask_(p); float z = e.z - .015 + .22 * e.x * e.x + .10 * e.y * e.y; float2 g = float2(abs(e.x), e.y); float o = smin(length((g - float2(.27, -.01)) / float2(1.12, .84)) - .245, box2(g - float2(.05, .06), float2(.20, .10), .05), .09); ADD(push(o, z, .045, .035) * 1.0, 11) ADD(length(float2(o + .004, z)) * 1.1 - .025, 12)
      float2 s = float2(abs(e.x) - .53, e.y - .02); ADD(max(max(abs(s.y + .16 * s.x) - .035, abs(z - .22 * s.x * 0.0) - .010), max(-s.x, s.x - .10)) * .9, 12) 
      float l = abs(length((g - float2(.28, .055)) ) - .115) - .010; l = max(l, g.y + .01); ADD(push(l, z - .046, .010, .005) * .75, 13) for (int i = -1; i < 2; i++) { float2 u1 = rot(g - float2(.28, .055), .55 * float(i)); ADD(push(box2(u1 + float2(0, .145), float2(.008, .026), .004), z - .046, .010, .004) * .75, 13) } }
""", """
    if (id < 10.5) { m = cloth(p, lin(0xC9D3DC)); float g = sin(p.x * 230) * sin(p.y * 230); m.col = m.col * (1 + .07 * g); m.sheen = float3(.06); } else if (id < 11.5) { m.col = lin(0x2A1A78); m.coat = .55; m.coatrough = .30; m.rough = .5; m.sheen = lin(0x7A6AE0) * .30; m.bs = 7; m.bh = .010; } else if (id < 12.5) { m.col = lin(0x160E4A); m.coat = .4; m.coatrough = .35; } else m = steel(lin(0xE8C06A), .2);
"""),
    # A candle in a glass, its flame lit
    "Calm": ("""
    float3 q = p + float3(0, .22, 0); float r = length(q.xz);
    ADD(both(abs(r - .56) - .020, abs(q.y) - .66, .018) * .9, 20) ADD(cyl(q + float3(0, .62, 0), .56, .045, .02), 20)
    ADD(max(cyl(q + float3(0, .22, 0), .530, .345, .02), -(length(q - float3(0, .34, 0)) - .265)) - .004 * noise(q * 5), 10) ADD(rod(q, float3(0, .06, 0), float3(.012, .24, 0), .014), 11)
    { float3 f = q - float3(.012, .42, 0); float t = clamp((f.y + .17) / .46, 0.0, 1.0); float R = .105 * pow(max(.0, sin(3.14159 * pow(t, .62))), .85) + .004; ADD(max(length(f.xz) - R, max(f.y - .29, -f.y - .17)) * .6, 12) }
""", """
    float3 q = p + float3(0, .22, 0);
    if (id > 19.5) m = glassy(float3(1, .95, .88)); else if (id < 10.5) { m.col = lin(0xE0705A); m.rough = .7; m.coat = .35; m.coatrough = .3; float d = length(q - float3(0, .42, 0)); m.glow = lin(0xFF9A4A) * (1.1 * exp(-d * 3.6)); } else if (id < 11.5) m = black(.5); else { m = black(.4); m.coat = 0; float t = clamp((q.y - .25) / .46, 0.0, 1.0); m.glow = mix(lin(0xFFF0B8) * 2.6, lin(0xFF8A1E) * 1.9, smoothstep(.35, 1.0, t)); if (t < .10) m.glow = lin(0x4A78FF) * 1.0; }
"""),
    # An old football of leather panels, laced
    "Sports": ("""
    float3 q = p; float r = length(q); float3 d = q / max(r, .001); float3 b = float3(rot(d.xy, .35), d.z); b = float3(rot(b.xz, .55).x, b.y, rot(b.xz, .55).y); b = float3(b.x, rot(b.yz, .38));
    float3 a = abs(b); float top = max(a.x, max(a.y, a.z)); float2 f = a.z >= top ? b.xy / b.z : a.x >= top ? b.yz / b.x : b.zx / b.y; float edge = 1 - max(abs(f.x), abs(f.y)); float seam = min(edge * .72, abs(abs(f.y) - .345) * .72); ADD((r - .90 + .026 * exp(-seam * seam * 1900)) * .9, 10)
    if (b.z > 0) { float3 s = float3(b.x / b.z, b.y / b.z, r - .90); ADD(max(max(abs(s.y) - .016, abs(s.x) - .36), abs(s.z) - .012) * .6, 12) float k = clamp(round(s.x / .125), -2.0, 2.0); float2 e = float2(s.x - k * .125, s.y); ADD(max(length(float2(e.x + .18 * e.y, s.z - .012 + .9 * e.y * e.y)) - .021, abs(e.y) - .105) * .6, 11) ADD(length(float3(e.x + .18 * e.y, abs(e.y) - .105, s.z)) * .6 - .013, 12) }
""", """
    if (id < 10.5) { float3 d = normalize(p); float3 b = float3(rot(d.xy, .35), d.z); b = float3(rot(b.xz, .55).x, b.y, rot(b.xz, .55).y); b = float3(b.x, rot(b.yz, .38)); float3 a = abs(b); float top = max(a.x, max(a.y, a.z)); float2 f = a.z >= top ? b.xy / b.z : a.x >= top ? b.yz / b.x : b.zx / b.y; float k = a.z >= top ? 1 : a.x >= top ? 2 : 3; float v = noise(float3(k * 7, floor((f.y + 1.035) / .69) * 5, 2)); m = leather(p * 2.6, 0xA85A24); m.col = lin(0xA85A24) * (.86 + .10 * fbm(p * 5) + .05 * grain(p * 2.6)) * (.90 + .30 * v); m.col = mix(m.col, lin(0xC98A54), .45 * smoothstep(.15, .6, fbm(p * 2.3 + 4))); m.coatrough = .30; m.bs = 34; m.bh = .0012; float edge = min(1 - max(abs(f.x), abs(f.y)), abs(abs(f.y) - .345)); m.col = m.col * (.40 + .60 * smoothstep(.0, .05, edge)); float st = abs(edge - .045); if (st < .007 && fract((abs(f.y) > .95 ? f.x : f.x) * 17) < .6) m.col = lin(0xE8D6B0); }
    else if (id < 11.5) { m = cloth(p, float3(.80, .76, .66)); } else m = black(.5);
"""),
    # A briefcase of dark green leather, two brass locks
    "Work": ("""
    float3 q = p + float3(0, .14, 0);
    ADD(box(q, float3(.96, .64, .22), .09), 10) ADD(max(abs(box2(q.xy, float2(.96, .64), .09) + .0) - .012, abs(q.z) - .012), 13)
    { float o = box2(q.xy - float2(0, .26), float2(.965, .39), .10); ADD(push(o, q.z - .225, .022, .012), 11) ADD(box(q - float3(0, .635, .02), float3(.93, .022, .22), .015), 11) }
    { float x = abs(q.x) - .52; ADD(push(box2(float2(x, q.y - .03), float2(.075, .40), .02), q.z - .250, .016, .010), 10) ADD(push(box2(float2(x, q.y + .20), float2(.105, .125), .03), q.z - .275, .022, .010), 12) ADD(push(box2(float2(x, q.y + .17), float2(.060, .040), .012), q.z - .305, .022, .010), 12) ADD(disc(float3(x, q.y + .265, q.z - .300), .024, .012, .004), 14) }
    { float2 e = float2(abs(q.x), q.y - .66); float t = min(seg2(e, float2(0, .24), float2(.20, .24)), min(arc2(e, float2(.20, .16), .08, .785, .785), seg2(e, float2(.28, .16), float2(.30, .02)))); ADD(wire(t, q.z, .046), 10) ADD(wire(abs(length(e - float2(.30, .02)) - .055), q.z, .018), 12) ADD(box(float3(e.x - .30, e.y + .015, q.z), float3(.085, .025, .06), .012), 12) }
    ADD(length(float3(abs(q.x) - .90, abs(q.y + .0) - .58, q.z - .205)) - .035, 12)
""", """
    if (id < 11.5) { m = leather(p * 2.6, id < 10.5 ? 0x0E4A3A : 0x135A46); m.coat = .7; float3 q = p + float3(0, .14, 0); if (id > 10.5) { float o = box2(q.xy - float2(0, .26), float2(.965, .39), .10); if (abs(o + .040) < .006 && fract((abs(o) < 1 ? q.x + q.y : q.x) * 19) < .62) m.col = lin(0xD8C48A); } } else if (id < 12.5) { m = steel(lin(0xE6B450), .09); m.glow = lin(0xE6B450) * .06; } else if (id < 13.5) m = black(.4); else m = black(.3);
"""),
    # A box in patterned paper, a satin ribbon and a blank card
    "Gifts": ("""
    float3 q = p + float3(0, .26, 0); q = float3(rot(q.xz, .50).x, q.y, rot(q.xz, .50).y);
    ADD(box(q + float3(0, .10, 0), float3(.60, .46, .60), .015), 10) ADD(box(q - float3(0, .40, 0), float3(.645, .115, .645), .015), 11)
    { float2 a = float2(min(abs(q.x), abs(q.z)), 0); float hug = min(box(q + float3(0, .10, 0), float3(.607, .467, .607), .015), box(q - float3(0, .40, 0), float3(.653, .123, .653), .015)); ADD(max(hug, a.x - .095), 12) }
    { float3 b = p - float3(0, .33, 0); for (int s = 0; s < 2; s++) { float3 e = float3(s == 0 ? b.x : -b.x, b.y, b.z - .02); e = float3(rot(e.xy, .50), e.z); float2 c = (e.xy - float2(.29, .015)) / float2(1.32, .82); float g = max(abs(length(c) - .185) - .013, abs(e.z) - .115 * smoothstep(-.02, .26, e.x) - .035); ADD(g * .7 - .004, 12) float3 t = float3(s == 0 ? b.x : -b.x, b.y, b.z - .12); float2 l = rot(t.xz, -.95); ADD(max(max(abs(l.y) - .080, abs(t.y - .015 - .035 * sin(l.x * 11)) - .010), max(-l.x, l.x - .52 + .8 * abs(abs(l.y) - .0) * .7)) * .7, 12) } ADD(egg(b - float3(0, .025, .02), float3(.085, .075, .10)), 12) }
    { float3 c = q - float3(.28, -.12, .622); c = float3(rot(c.xy, -.20), c.z); ADD(max(push(box2(c.xy, float2(.15, .105), .02), c.z, .010, .004), -(length(c.xy - float2(-.11, .065)) - .016)), 13) }
""", """
    float3 q = p + float3(0, .26, 0); q = float3(rot(q.xz, .50).x, q.y, rot(q.xz, .50).y);
    if (id < 11.5) { m = paper(p, id < 10.5 ? 0x7A2A8C : 0x8A349C); m.coat = .45; m.coatrough = .25; float3 nn = float3(rot(n.xz, .50).x, n.y, rot(n.xz, .50).y); float3 b = abs(nn); float2 s = b.y > .7 ? q.xz : b.z > b.x ? q.xy : q.zy; float2 g = s / .15; g.x += .5 * fmod(floor(g.y) + 40, 2); g = fract(g) - .5; if (length(g) < .17) m.col = lin(0xF0CE7A); } else if (id < 12.5) { m.col = lin(0xE8A80E); m.coat = .7; m.coatrough = .22; m.rough = .5; m.sheen = lin(0xFFD870) * .25; } else m = paper(p, 0xF4EEDF);
"""),
    # A clipboard with a steel clip, three ticks in ink
    "Tasks": ("""
    float3 q = tip(p + float3(0, .04, 0), .06); q = float3(rot(q.xy, .07), q.z);
    ADD(push(box2(q.xy, float2(.70, .92), .07), q.z + .02, .035, .012), 10) for (int i = 0; i < 3; i++) { float t = float(i); float3 e = float3(rot(q.xy, .012 * (t - 1)), q.z); ADD(push(box2(e.xy + float2(0, .05), float2(.60, .80), .008), e.z - .024 - .009 * t - .05 * smoothstep(-.60, -.95, e.y + .35 * (e.x - .5)) * smoothstep(.0, .6, e.x), .0045, .002) * .8, 11) }
    ADD(push(box2(q.xy - float2(0, .80), float2(.30, .075), .03), q.z - .070, .030, .015), 12) ADD(push(max(length(q.xy - float2(0, .89)) - .145, -(length(q.xy - float2(0, .925)) - .060)), q.z - .055, .018, .010), 12) ADD(cyl((q - float3(0, .755, .105)).yxz, .032, .27, .01), 12) ADD(disc(float3(abs(q.x) - .22, q.y - .815, q.z - .100), .022, .012, .008), 13)
""", """
    float3 q = tip(p + float3(0, .04, 0), .06); q = float3(rot(q.xy, .07), q.z);
    if (id < 10.5) { m = lacquer(lin(0x0E5A9A), .12); m.coat = .8; } else if (id < 11.5) { m = paper(p, 0xF6F2E8); for (int i = 0; i < 3; i++) { float2 s = q.xy - float2(-.38, .40 - .40 * float(i)); if (abs(box2(s, float2(.095, .095), .015)) < .009) m.col = float3(.06, .07, .09); float w1 = .010 + .010 * smoothstep(-.02, .2, s.x); float tick = min(seg2(s, float2(-.055, .01), float2(-.005, -.055)), seg2(s, float2(-.005, -.055), float2(.135, .145))) - w1 - .003 * noise(p * 30); if (tick < 0) m.col = lin(0x0E7A3A); float wide = i == 0 ? .66 : i == 1 ? .52 : .60; float l = seg2(s, float2(.22, .035 + .0 * s.x), float2(.22 + wide, .035)); float l2 = seg2(s, float2(.22, -.055), float2(.10 + wide * .8, -.055)); if (min(l, l2) < .013) m.col = float3(.30, .33, .38); } }
    else if (id < 12.5) m = steel(lin(0xE2E2DE), .10); else m = steel(lin(0xB8B8B4), .2);
"""),
    # A small webcam on a bendy foot, a green light
    "Meetings": ("""
    float3 q = p - float3(0, .36, .05); q = tip(q, .10); q = float3(rot(q.xz, .16).x, q.y, rot(q.xz, .16).y);
    ADD(box(q, float3(.72, .36, .20), .19), 10) ADD(push(box2(q.xy, float2(.655, .295), .27), q.z - .190, .025, .012), 11)
    ADD(disc(q - float3(0, 0, .225), .265, .040, .018), 12) ADD(disc(q - float3(0, 0, .265), .215, .012, .004), 13) ADD(max(length(q - float3(0, 0, .10)) - .255, length(q.xy) - .165), 14)
    ADD(disc(q - float3(.46, .0, .215), .034, .012, .006), 15) { float2 g = float2(q.x + .46, q.y); float2 c = clamp(round(g / .058), -1.0, 1.0) * .058; ADD(disc(float3(g - c, q.z - .216), .013, .006, .002), 13) }
    { float3 f = p + float3(0, .0, -.02); for (int i = 0; i < 9; i++) { float t = float(i) / 8; float3 c = float3(.11 * sin(t * 6.0), -.04 - .66 * t, .0); ADD(length((f - c) * float3(1, 1.15, 1)) - .078, 16) } }
    ADD(cyl(p + float3(0, .82, 0), .44, .050, .035), 11) ADD(length(float2(length(p.xz) - .435, p.y + .85)) - .022, 12) ADD(cyl(p + float3(0, .765, 0), .12, .03, .015), 12)
""", """
    if (id < 10.5) { m = lacquer(float3(.72, .73, .72), .16); m.coat = .8; } else if (id < 11.5) m = black(.05); else if (id < 12.5) m = steel(lin(0xDEDEDA), .10); else if (id < 13.5) m = black(.35);
    else if (id < 14.5) { m = black(.01); float3 q = p - float3(0, .36, .05); float r = length(q.xy); m.col = mix(float3(.004), float3(.03, .015, .10), smoothstep(.05, .15, r)); m.glow = lin(0x5A3AE0) * .10 * smoothstep(.06, .13, r) + float3(.5, .55, .6) * smoothstep(.030, .018, length(q.xy - float2(-.06, .07))); } else if (id < 15.5) m = lit(0x34E070); else m = rubber(0xD8481A);
"""),
}
