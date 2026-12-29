"""Two more kinds of small things, each with shapes of its own: real, as they are made of metal, leather, glass, enamel and wood,
and clay, kneaded and pressed by hand. python3 tools/soft3d.py --world=real (or clay) Phone Camera Clock

A thing: (shape, look). The same view and light as objects.py: x and y from about -1 to 1, z toward us, ids from 10 on."""

import real
import real2
import real3
import real4
import real5

REAL_HEAD = """
// brushed: fine scratches along x, or round the axis z. The scratches part the light, so the metal is never a mirror
static Look brushed(float3 p, uint c, float r = .26) { float g = noise(float3(p.x * 3, p.y * 170, p.z * 170)) * .6 + noise(float3(p.x * 7 + 4, p.y * 390, p.z * 390)) * .4; Look m = steel(lin(c) * (1 + .16 * g), r + .07 * g); return m; }
static Look spun(float3 p, float3 c, uint k, float r = .20) { float g = noise(float3(length(p.xy - c.xy) * 210, atan2(p.y - c.y, p.x - c.x) * 1.5, 3)); return steel(lin(k) * (1 + .12 * g), r + .06 * g); }
// leather: grains with furrows between them. The furrows are in the shape, here they are only darker
static float grain(float3 p) { float3 k = cells(p * 19 + .35 * noise(p * 9)); return smoothstep(.02, .30, k.y - k.x); }
static Look leather(float3 p, uint c) { Look m; float k = grain(p); m.col = lin(c) * (.45 + .60 * k) * (1 + .16 * fbm(p * 3)); m.coat = .55; m.coatrough = .34 - .08 * k; m.rough = .8; return m; }
// bakelite: deep color with a cloud in it, polished, a few hairlines from years of use
static Look bakelite(float3 p, uint c) { Look m; m.col = lin(c) * (1 + .22 * fbm(p * 2.2 + 3)); m.coat = 1; m.coatrough = .045 + .03 * smoothstep(.1, .5, noise(p * 2.7)); m.bs = 26; m.bh = .00025; return m; }
static Look enamel(float3 c) { Look m; m.col = c; m.coat = .8; m.coatrough = .10; return m; }
static Look black(float r = .35) { Look m; m.col = float3(.012, .012, .014); m.coat = .8; m.coatrough = r; return m; }
// the front of a lens: dark, with the violet and amber of its coating where it turns away
static Look lens(float3 n, float3 q) { Look m; float r = length(q.xy); m.col = float3(.004, .005, .010); m.coat = 1; m.coatrough = .008; float a = smoothstep(.05, .28, r);
    float3 h = normalize(float3(.42, -.60, .55)); m.glow = mix(float3(.02, .05, .11), float3(.10, .03, .16), a) * .7 + float3(.55, .24, .07) * .5 * smoothstep(.86, 1.0, dot(n, h)); return m; }
"""

CLAY_HEAD = """
// kneaded: no surface is even and no circle round
static float knead(float3 p, float s) { return .020 * noise(p * 1.9 + s) + .009 * noise(p * 4.7 + s * 3) + .0025 * noise(p * 13 + s); }
// a finger was here: a shallow dent, and in it the fine lines of the skin. c: where, a: which way it pressed, r: how wide
static float thumb(float3 p, float3 c, float3 a, float r, float deep = .045) { float3 q = p - c; float k = dot(q, a); float3 t = q - a * k; float d = length(t) / r; if (d > 2.2 || abs(k) > .30) return 0; float g = exp(-d * d * 1.7);
    float3 o = t + a * 0 + float3(.5 * r, .9 * r, 0); float w = length(o) + .022 * noise(p * 5.5); return deep * g + .0032 * smoothstep(.12, .6, g) * sin(w * 165); }
// a roll of clay between a and b, thicker here and thinner there
static float roll(float3 p, float3 a, float3 b, float r, float s) { return rod(p, a, b, r * (1 + .10 * noise(p * 3.1 + s))); }
// a roll laid in a ring; at angle j one end lies over the other
static float coil(float3 q, float R, float r, float j, float s) { float t = atan2(q.y, q.x), d = t - j; d = d - 6.28319 * round(d / 6.28319); float over = exp(-d * d * 28); float w = R * (1 + .018 * noise(float3(cos(t) * 1.6, sin(t) * 1.6, s)));
    float a = length(float2(length(q.xy) - w, q.z)) - r * (1 + .09 * noise(float3(cos(t) * 2.4, sin(t) * 2.4, s + 5))); float2 e = float2(cos(j + .10), sin(j + .10)) * (w + .05); return smin(a, egg(q - float3(e, r * .55), float3(r * 1.25, r * 1.25, r * .8)), .035) + .012 * over * smoothstep(0.0, .05, abs(d)); }
// matte through and through, with a second color not quite kneaded in, and fine crumbs
static Look dough(float3 p, uint c, uint o, float s) { Look m; float k = smoothstep(.10, .55, noise(float3(p.x * 1.7 + .8 * noise(p * 2.3 + s), p.y * 4.2, p.z * 2.0) + s)); m.col = mix(lin(c), lin(o), k * .45) * (1 + .07 * fbm(p * 8 + s)); m.rough = 1; m.sheen = m.col * .16; m.coat = .10; m.coatrough = .62; m.bs = 34; m.bh = .0011; return m; }
"""

REAL = {
    # A desk telephone of the 1950s: red bakelite, a dial of polished steel over an ivory number ring
    "Phone": ("""
    float3 q = p - float3(0, -.36, -.06);
    { float k = clamp((q.y + .52) / 1.04, 0.0, 1.0); float2 w = float2(mix(.90, .56, k * k * (3 - 2 * k)), mix(.66, .34, k)); float body = push(box2(q.xz, w, .20), q.y, .52, .09) * .72; ADD(body, 10)
      ADD(push(box2(q.xz, float2(.93, .69), .22), q.y + .53, .035, .02) * .9, 15) }
    { float3 c = float3(abs(q.x) - .42, q.y - .60, q.z); float saddle = box(c, float3(.10, .16, .26), .06); saddle = max(saddle, -(length(float2(c.y - .20, c.z)) - .15)); ADD(saddle, 10) ADD(cyl(c - float3(0, .02, .22), .035, .10, .015), 13) }
    { float3 d = q - float3(0, -.05, .515); float3 l = float3(d.x, d.y * .956 - d.z * .293, d.y * .293 + d.z * .956); float r = length(l.xy);
      ADD(disc(l, .455, .035, .02), 13) ADD(disc(l - float3(0, 0, .035), .425, .018, .008), 11)
      float a = atan2(l.y, l.x), s = 6.28319 / 12; float n = clamp(round((a + 1.05) / s + (a < -1.05 ? 12.0 : 0.0)), 1.0, 10.0); float b = n * s - 1.05; float2 hole = float2(cos(b), sin(b)) * .310;
      float plate = max(disc(l - float3(0, 0, .085), .405, .014, .008), -(length(l.xy - hole) - .066)); ADD(plate, 12)
      ADD(disc(l - float3(0, 0, .10), .165, .020, .012), 13) ADD(disc(l - float3(0, 0, .112), .140, .014, .006), 14)
      ADD(rod(l, float3(.265, -.370, .05), float3(.185, -.262, .118), .017), 13) (void) r; }
    { float3 hs = p - float3(0, .40, -.04); float3 c = hs - float3(0, -2.35, 0); float t = clamp(atan2(c.x, c.y), -.315, .315); float grip = length((c - float3(sin(t) * 2.47, cos(t) * 2.47, 0)) * float3(1, 1, .92)) - .098;
      float3 e = float3(abs(hs.x) - .80, hs.y + .02, hs.z); float2 v = rot(e.xy, -.16); float3 f = float3(v.x, v.y, e.z); float cup = cyl(f + float3(0, .10, 0), .225, .105, .06); float neck = egg(f - float3(0, .02, 0), float3(.20, .13, .19));
      ADD(smin(grip, smin(cup, neck, .10), .13) * .88, 10) ADD(cyl(f + float3(0, .205, 0), .205, .022, .012), 15) }
""", """
    float3 q = p - float3(0, -.36, -.06); float3 d = q - float3(0, -.05, .515); float3 l = float3(d.x, d.y * .956 - d.z * .293, d.y * .293 + d.z * .956); float r = length(l.xy);
    if (id < 10.5) m = bakelite(p, 0xB01E16);
    else if (id < 11.5) { float a = atan2(l.y, l.x), s = 6.28319 / 12; float k = round((a + 1.05) / s + (a < -1.05 ? 12.0 : 0.0)); float b = k * s - 1.05; float2 h = l.xy - float2(cos(b), sin(b)) * .310; m = enamel(float3(.80, .74, .60)); if (k > .5 && k < 10.5 && num(h / .080, int(k + .5) % 10) < .085) m.col = float3(.02); }
    else if (id < 12.5) m = spun(l, float3(0), 0xE2E2DE, .15);
    else if (id < 13.5) m = steel(lin(0xE8E6E0), .07);
    else if (id < 14.5) { m = enamel(float3(.82, .78, .68)); if (abs(l.y) < .006 && abs(l.x) < .085) m.col = float3(.25, .05, .04); if (r > .118) m.col = float3(.35, .05, .04); }
    else m = black(.30);
"""),
    # A viewfinder camera of the 1960s: satin steel over grained leather, a lens with a ribbed ring
    "Camera": ("""
    float3 q = p + float3(0, .06, 0); float plan = box2(q.xz, float2(1.02, .25), .20);
    { float skin = push(box2(q.xz, float2(1.0, .235), .19), q.y + .05, .46, .01); if (skin < .05) skin += .007 * (1 - grain(p)); ADD(skin * .8, 10) }
    ADD(push(plan, q.y - .53, .13, .035), 11) ADD(push(plan, q.y + .57, .075, .025), 11)
    { float hump = push(box2(q.xz - float2(.10, 0), float2(.50, .19), .08), q.y - .70, .075, .03); ADD(hump, 11) }
    ADD(cyl(q - float3(-.70, .70, 0), .150 + .005 * cos(atan2(q.z, q.x + .70) * 34), .055, .012) * .8, 12)
    ADD(cyl(q - float3(.80, .68, .02), .105, .04, .012), 12) ADD(cyl(q - float3(.80, .74, .02), .058, .05, .02), 13)
    { float2 f = q.xy - float2(.40, .54); ADD(push(box2(f, float2(.155, .088), .025), q.z - .255, .020, .01), 13) ADD(push(box2(f, float2(.122, .058), .012), q.z - .268, .012, .004), 15) }
    { float2 f = q.xy - float2(-.05, .54); ADD(push(box2(f, float2(.075, .050), .012), q.z - .255, .014, .006), 15) }
    { float3 l = q - float3(-.06, -.09, 0); float a = atan2(l.y, l.x), r = length(l.xy);
      ADD(disc(l - float3(0, 0, .27), .50, .040, .018), 12)
      ADD(disc(l - float3(0, 0, .36), .445, .070, .015), 14)
      { float rib = .455 + .010 * smoothstep(-.35, .35, cos(a * 48)); ADD(disc(l - float3(0, 0, .475), rib, .050, .010) * .72, 12) }
      { float ring_ = max(disc(l - float3(0, 0, .565), .400, .060, .016), -(r - .335)); ADD(ring_, 14) }
      { float in_ = max(disc(l - float3(0, 0, .555), .336, .055, .004), -(length(float2(r, (l.z - 1.02) * .30)) - .325)); ADD(in_ * .8, 16) }
      ADD(max(disc(l - float3(0, 0, .53), .262, .035, .01), -(r - .235)), 13)
      ADD(egg(l - float3(0, 0, .475), float3(.240, .240, .085)), 17) }
    ADD(hoop(float3(abs(q.x) - 1.045, q.y - .40, q.z).xzy, .050, .014), 13)
""", """
    float3 q = p + float3(0, .06, 0); float3 l = q - float3(-.06, -.09, 0); float r = length(l.xy), a = atan2(l.y, l.x);
    if (id < 10.5) m = leather(p, 0x5A3320);
    else if (id < 11.5) m = brushed(p, 0xDCDAD4, .27);
    else if (id < 12.5) m = l.z > .2 && r < .6 ? spun(l, float3(0), 0xD8D6D0, .20) : brushed(p, 0xD0CEC8, .20);
    else if (id < 13.5) m = steel(lin(0xEDEBE6), .07);
    else if (id < 14.5) { m = black(.22); if (l.z < .432 && r > .440) { float t = fract(a * 24 / 6.28319); if (abs(t - .5) < .06 && l.z > .33) m.col = float3(.75); } if (l.z > .62 && r > .345 && r < .385) { float t = fract(a * 60 / 6.28319); if (abs(t - .5) < .13 && sin(a * 5) > .1) m.col = float3(.55); } }
    else if (id < 15.5) { m = black(.01); m.glow = float3(.012, .030, .050); }
    else if (id < 16.5) m = black(.45);
    else m = lens(n, l - float3(0, 0, .475));
"""),
    # A wall clock: turned cherry wood, a brass bezel, an enamel dial, blued steel hands under domed glass
    "Clock": ("""
    float r = length(p.xy);
    { float k = r - .835; float ring_ = length(float2(k * .92, (p.z + .02) * 1.0)) - .165; ring_ = smin(ring_, length(float2(r - .955, p.z + .10)) - .055, .02); ring_ = max(ring_, -(length(float2(r - .735, p.z - .115)) - .030)); ADD(ring_ * .9, 10) }
    ADD(disc(p + float3(0, 0, .10), .93, .06, .02), 10)
    ADD(length(float2(r - .690, (p.z - .085) * .8)) - .036, 11)
    ADD(disc(p - float3(0, 0, .015), .690, .020, .004), 12)
    { float2 hd = rot(p.xy, -1.0); float w = .030 * smoothstep(-.17, .02, hd.y) * (1 - .80 * smoothstep(.12, .42, hd.y)) + .007; ADD(push(max(abs(hd.x) - w, abs(hd.y - .125) - .305), p.z - .062, .006, .002), 13) }
    { float2 hd = rot(p.xy, .52); float w = .024 * smoothstep(-.20, .02, hd.y) * (1 - .80 * smoothstep(.20, .60, hd.y)) + .006; ADD(push(max(abs(hd.x) - w, abs(hd.y - .200) - .400), p.z - .080, .006, .002), 13) }
    { float2 hd = rot(p.xy, 2.35); ADD(push(max(abs(hd.x) - .0045, abs(hd.y - .17) - .42), p.z - .096, .004, .001), 15) ADD(push(length(hd + float2(0, .17)) - .030, p.z - .096, .004, .001), 15) }
    ADD(disc(p - float3(0, 0, .085), .040, .030, .008), 11)
    if (clear) { float3 g = p - float3(0, 0, -1.375); float dome = max(abs(length(g) - 1.62) - .007, r - .672); ADD(max(dome, .07 - p.z), 20) }
""", """
    float r = length(p.xy), a = atan2(p.x, p.y);
    if (id < 10.5) { float3 w = float3(p.x * .9, p.y + .08 * sin(p.x * 2.1), p.z * 1.4); m = wood(w, lin(0xC07038), lin(0x7E3C1A)); float pore = smoothstep(.35, .7, noise(float3(p.x * 14, p.y * 210, p.z * 90))); m.col *= 1 - .35 * pore; m.coat = .9; m.coatrough = .16; }
    else if (id < 11.5) m = spun(p, float3(0), 0xE2B45C, .13);
    else if (id < 12.5) { m = enamel(float3(.86, .83, .75) * (1 + .03 * fbm(p * 4))); float h = a * 12 / 6.28319, k = abs(h - round(h)) * r * .5236; bool q3 = fmod(round(h) + 12, 3) < .5; float t = a * 60 / 6.28319, j = abs(t - round(t)) * r * .10472;
      if (r > .590 && r < .632 && j < .0035) m.col = float3(.05); if (abs(r - .636) < .003 || abs(r - .586) < .002) m.col = float3(.06);
      if (r > (q3 ? .420 : .470) && r < .565 && k < (q3 ? .020 : .012)) m.col = float3(.035); if (r < .10 && r > .094) m.col = float3(.30, .25, .15); }
    else if (id < 13.5) { m = steel(float3(.055, .10, .32), .16); }
    else if (id < 15.5) m = lacquer(lin(0xB5261C), .08);
    else { m = glassy(float3(.97, .99, .98)); }
"""),
}

CLAY = {
    # The handset is one fat roll with its ends pressed flat, the cord a thin roll laid in bends
    "Phone": ("""
    float3 q = float3((p.x - p.y) * .7071, -(p.x + p.y) * .7071 - .16, p.z - .06);
    { float3 c = q - float3(0, -.86, 0); float t = clamp(atan2(c.x, c.y), -.74, .74); float grip = length((c - float3(sin(t) * 1.13, cos(t) * 1.13, 0)) * float3(1, 1, .94)) - .205; float3 e = float3(abs(q.x) - .76, q.y + .20, q.z); e = float3(rot(e.xy, .30), e.z);
      float ear = egg(e, float3(.31, .28, .31)); float d = smin(grip, ear, .16); d = both(d, -(q.y + .47), .10); d += knead(p, 2) + thumb(q, float3(-.05, .47, .10), normalize(float3(0, -.8, -.6)), .17) + thumb(q, float3(-.70, .02, .24), normalize(float3(.25, -.4, -.9)), .15) + thumb(q, float3(.78, -.04, .26), normalize(float3(-.2, -.3, -.93)), .14, .035); ADD(d * .66, 10)
      { float3 k = q - float3(q.x > 0 ? .80 : -.80, -.485, .01); float f = egg(k, float3(.235, .085, .235)) + knead(p, q.x > 0 ? 7 : 5) * .8; ADD(f * .7, 11) } }
    { float3 k = float3((p.x + p.y) * .7071 + .02, (p.x - p.y) * .7071 - .03, p.z + .12); float2 s = k.xy - float2(.60 - .30 * smoothstep(.45, .85, k.y), 0); s.x += .10 * sin(k.y * 9.5); float g = length(float2(s.x * .72, p.z + .06)) - .070; g = max(g, abs(k.y - .17) - .63) + knead(p, 9) * .4; ADD(g * .60, 12) }
""", """
    if (id < 10.5) m = dough(p, 0xE5472F, 0xF27A3E, 2); else if (id < 11.5) m = dough(p, 0xFFD34A, 0xF6A62E, 5); else m = dough(p, 0x2FA79B, 0x63C9A8, 9);
"""),
    # A brick of clay, patted into shape; a roll laid round for the lens, a ball pressed in, small bits stuck on
    "Camera": ("""
    { float d = box(p + float3(0, .12, 0), float3(.98, .64, .33), .24); d = smin(d, box(p - float3(-.10, .52, 0), float3(.40, .24, .25), .17), .14); d += knead(p, 1) * 1.25 + thumb(p, float3(-.76, .22, .32), float3(0, 0, -1), .16) + thumb(p, float3(.80, -.52, .30), normalize(float3(-.2, .2, -1)), .17) + thumb(p, float3(-.74, -.56, .30), normalize(float3(.2, .2, -1)), .15, .035) + thumb(p, float3(.62, .50, .10), float3(0, -1, 0), .17, .04); ADD(d * .68, 10) }
    { float3 q = p - float3(-.02, -.16, .36); ADD((egg(q, float3(.47, .47, .10)) + knead(p, 3) * .6) * .8, 13) ADD((coil(q - float3(0, 0, .06), .435, .105, 2.2, 4) + knead(p, 6) * .5) * .66, 11)
      ADD((egg(q - float3(0, 0, .08), float3(.285, .275, .165)) + knead(p, 8) * .7) * .75, 12) ADD((egg(q - float3(-.10, .11, .225), float3(.070, .060, .030)) + knead(p, 5) * .2) * .8, 11) }
    { float3 q = p - float3(.66, .27, .34); ADD((egg(q, float3(.135, .115, .070)) + knead(p, 11) * .5) * .8, 14) }
    { float3 q = p - float3(-.68, .57, .02); ADD((egg(q, float3(.165, .110, .155)) + knead(p, 12) * .6 + thumb(p, float3(-.68, .67, .04), float3(0, -1, 0), .09, .025)) * .66, 15) }
""", """
    if (id < 10.5) m = dough(p, 0x3F86D8, 0x6FB2EC, 1); else if (id < 11.5) m = dough(p, 0xFFF0D2, 0xF3D6A4, 4); else if (id < 12.5) m = dough(p, 0x2C2F55, 0x4A4F86, 8);
    else if (id < 13.5) m = dough(p, 0x22264A, 0x3A3F70, 3); else if (id < 14.5) m = dough(p, 0xFFCB3D, 0xF7A028, 11); else m = dough(p, 0xE8472F, 0xF47A45, 12);
"""),
    # A pat of clay for the dial, a roll round it, balls pressed flat for the hours, hands rolled thin
    "Clock": ("""
    float3 q = p - float3(0, .06, 0);
    { float d = disc(q, .76, .16, .13) + knead(p, 1) * 1.2 + thumb(q, float3(-.30, -.34, .16), float3(0, 0, -1), .17, .035) + thumb(q, float3(.34, -.30, .16), float3(0, 0, -1), .14, .028); ADD(d * .68, 10) }
    ADD((coil(q - float3(0, 0, .04), .800, .165, -.75, 2) + knead(p, 6) * .8 + thumb(q, float3(-.62, .60, .16), normalize(float3(.35, -.35, -.87)), .13, .035) + thumb(q, float3(.86, .20, .14), normalize(float3(-.5, -.1, -.86)), .12, .030)) * .64, 11)
    { float2 a = abs(q.xy); float2 c = a.x > a.y ? float2(q.x > 0 ? .52 : -.52, 0) : float2(0, q.y > 0 ? .52 : -.52); float s = c.x * 7 + c.y * 13; ADD((egg(q - float3(c, .165), float3(.080, .074, .050)) + .5 * knead(p, s)) * .8, 12) }
    ADD((roll(q, float3(0, -.02, .215), float3(-.03, .36, .200), .052, 3) + knead(p, 4) * .5) * .8, 13) ADD((roll(q, float3(0, -.02, .215), float3(.27, .13, .200), .056, 8) + knead(p, 9) * .5) * .8, 13)
    ADD((egg(q - float3(0, -.01, .245), float3(.098, .092, .065)) + knead(p, 5) * .5) * .8, 14)
    { float3 b = float3(abs(q.x) - .52, q.y + .90, q.z - .02); ADD((egg(b, float3(.190, .150, .200)) + knead(p, 10) * .9) * .75, 14) }
""", """
    if (id < 10.5) m = dough(p, 0xFFF1D6, 0xF4D9AE, 1); else if (id < 11.5) m = dough(p, 0xF58A2B, 0xFBB54A, 2); else if (id < 12.5) m = dough(p, 0x2FA79B, 0x63C9A8, 5);
    else if (id < 13.5) m = dough(p, 0x2C2F55, 0x4A4F86, 3); else m = dough(p, 0xE5472F, 0xF27A3E, 7);
"""),
}

WORLDS = {"real": (REAL_HEAD + real.HEAD + real2.HEAD + real3.HEAD + real4.HEAD + real5.HEAD, {**REAL, **real.REAL, **real2.REAL, **real3.REAL, **real4.REAL, **real5.REAL}), "clay": (CLAY_HEAD, CLAY)}

# Things whose glass (id 20) lets the ground through, and how much of the glass is left
CLEAR = {"Cloud": .30}
