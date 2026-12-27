"""The rooms. Each is a few shapes, what they are made of, and four lights. Lengths are in meters; the wall is at z = 0, one looks along -z.
Numbers below 10 are walls and floors, 10 and more stand before the clock, 50 to 52 are lamps."""

ROOMS = {}


def room(ident, **k):
    ROOMS[ident] = k


HEAD = "static float2 map(float3 p, constant float *u, bool clear) { float2 h = float2(1e9, 0);\n#define ADD(d, i) { float k_ = (d); if (k_ < h.x) h = float2(k_, i); }\n"
MID = "return h; }\nstatic Look look(float id, float3 p, float3 n, constant float *u) { Look m; int L = int(U(11)); (void) L;\n"
TAIL = "return m; }\n"

room("cobalt-room", hero=(0, 2.0, .6), tall=4.5, wide=2.75, sun=(-.62, .62, .48), shape="""
    float wall = p.z; { float2 q = float2(p.x - .0, p.y); float a = arch2(q, .78, 1.55); wall = max(p.z, -a);              // an arch into a white room
      float trim = push(abs(a + .0) - .045, p.z - .02, .05, .02); ADD(max(trim, -p.y), 1) }
    ADD(max(wall, -p.z - .35), 1)
    { float2 q = float2(abs(abs(p.x) - 1.75) - .55, p.y - 1.75); ADD(push(abs(box2(q, float2(.0, 1.15)) - .0) - .022, p.z, .03, .012), 1) }
    ADD(p.z + 2.6, 3)
    ADD(p.y, 2)
    ADD(cyl(p - float3(0, .30, 2.6), .66, .035, .03), 12)                                                                   // a low table
    ADD(cyl(p - float3(-.28, .14, 2.6), .12, .14, .03), 12) ADD(cyl(p - float3(.28, .14, 2.6), .12, .14, .03), 12)
    ADD(ball(p - float3(.0, 1.33, .62), .67), 10)
    ADD(cyl(p - float3(0, .52, .62), .24, .16, .02), 11)
    ADD(sofa(p, float3(0, 0, 2.9), 2.1, 1.0, 1.0), 13)
    """, look="""
    if (id < 1.5) m = paint(p, lin(0x1B2FD0)); else if (id < 2.5) { m = cloth(p, lin(0x1A2AA8)); m.sheen = lin(0x2A3FE0) * .6; } else if (id < 3.5) m = paint(p, lin(0x3F55D8));
    else if (id < 10.5) { m = lacquer(lin(0xF2611C), .02); float s[4] = {.12, 0, .30, .42}; m.glow = float3(1.0, .30, .05) * s[L] * (L == 3 ? .10 + .90 * pow(max(0.0, n.z), 1.5) : .35 + .65 * max(0.0, n.z)); } else if (id < 11.5) m = steel(float3(1.0, .64, .22), .15); else if (id < 12.5) m = marble(p * 1.6, lin(0xF0E9E2), lin(0x3A2A66), 1.3); else m = velvet(p, lin(0x1B34C8), 1.0);
    """, lamp=[((-.9, 1.9, -1.4), .2, (1.0, .80, .60)), ((-1.3, 2.0, 2.7), .16, (.9, .78, .9))])

room("sorbet-cutouts", hero=(0, 2.15, .8), tall=4.6, wide=2.9, sun=(-.70, .55, .46), shape="""
    { float2 q = float2(abs(p.x) - 1.05, p.y - 1.85); ADD(min(p.z, push(abs(box2(q, float2(.82, 1.45), .04)) - .025, p.z, .028, .014)), 1) }
    ADD(box(p - float3(0, .09, 0), float3(9, .09, .03), .01), 1)
    ADD(p.y, 2)
    { float2 q = p.xy - float2(-.80, 0); float a = length(q - float2(0, .55)) - .50; a = smin(a, length(q - float2(-.05, 1.28)) - .26, .30); a = smin(a, length(q - float2(-.32, 1.72)) - .15, .22); a = smin(a, length(q - float2(.24, 1.70)) - .19, .24); a = smin(a, length(q - float2(.33, .98)) - .14, .2);
      a = max(a, -(length(q - float2(-.06, .62)) - .15)); a = max(a, -(length(q - float2(.25, 1.72)) - .065)); ADD(push(a, p.z - .95, .035, .02), 10) }
    { float2 q = p.xy - float2(.02, 0); float a = box2(q - float2(.05, .4), float2(.30, .45), .2); a = smin(a, length(q - float2(-.10, 1.05)) - .27, .28); a = smin(a, length(q - float2(.10, 1.55)) - .22, .24); a = smin(a, length((q - float2(.03, 1.98)) * float2(1, .92)) - .165, .16);
      a = max(a, -(length(q - float2(-.10, 1.06)) - .10)); a = max(a, -(length(q - float2(.10, .52)) - .12)); ADD(push(a, p.z - .62, .035, .02), 11) }
    { float2 q = p.xy - float2(.86, 0); float a = length(q - float2(0, .48)) - .46; a = smin(a, length(q - float2(-.10, 1.12)) - .24, .3); a = smin(a, length(q - float2(.24, 1.46)) - .17, .22); a = smin(a, length(q - float2(-.22, 1.62)) - .20, .2); a = smin(a, length(q - float2(.38, .98)) - .10, .2);
      a = max(a, -(length(q - float2(.0, .50)) - .17)); a = max(a, -(length(q - float2(-.22, 1.63)) - .07)); ADD(push(a, p.z - 1.10, .035, .02), 12) }
    ADD(cyl(p - float3(.05, .40, 2.35), .95, .045, .04), 13) for (int i = 0; i < 3; i++) { float t = i * 2.094 + .5; ADD(cyl(p - float3(.05 + .5 * cos(t), .18, 2.35 + .5 * sin(t)), .125, .18, .02), 14) }
    ADD(sofa(p, float3(-2.6, 0, 4.0), 1.6, .8, 1.0), 15)
    ADD(egg(p - float3(.42, .60, 2.45), float3(.17, .15, .17)), 16) ADD(cyl(p - float3(.42, .82, 2.45), .035, .10, .02), 16)
    """, look="""
    if (id < 1.5) m = paint(p, lin(0xF3D3B4)); else if (id < 2.5) { m = plaster(p, lin(0xF0C3AA), .4); m.coat = .6; m.coatrough = .22; }
    else if (id < 10.5) m = paint(p, lin(0xA9DDB4)); else if (id < 11.5) m = paint(p, lin(0xD9566B)); else if (id < 12.5) m = paint(p, lin(0x4E93C8)); else if (id < 13.5) m = marble(p * 1.5, lin(0xF6ECE4), lin(0xC98A78), 1.2); else if (id < 14.5) m = wood(p.yxz, lin(0x4A2014), lin(0x7E3E22)); else if (id < 15.5) m = velvet(p, lin(0x4C8A4E)); else m = lacquer(lin(0xF4A62A));
    """)

room("rose-marble", hero=(0, 2.05, .7), tall=4.5, wide=2.8, sun=(-.60, .58, .55), shape="""
    ADD(p.z, 1) ADD(p.y, 2)
    ADD(box(p - float3(0, 3.0, .2), float3(9, .03, .22), .01), 1)
    { float s = .62; float x = p.x - s * round(p.x / s); ADD(box(float3(x, p.y - .47, p.z - .18), float3(s / 2 - .006, .43, .17), .012), 3) ADD(ringy((float3(x, p.y - .80, p.z - .375)).xzy, .0, .022), 11) }
    ADD(box(p - float3(0, .925, .2), float3(9, .022, .22), .008), 4)
    ADD(box(p - float3(.05, .55, 1.9), float3(.95, .55, .42), .012), 10)
    ADD(cyl(p - float3(0, 1.12, 1.9), .20, .02, .008), 12) ADD(cyl(p - float3(0, 1.46, 1.9), .032, .34, .01), 12)
    { float3 q = p - float3(0, 1.66, 1.9); float r = length(q.xz); float shell = abs(length(float3(q.x, q.y * 1.35, q.z)) - .52) - .012; ADD(max(shell, -q.y) , 12) }
    ADD(ball(p - float3(0, 1.70, 1.9), .12), 50)
    ADD(egg(p - float3(-.62, 1.24, 1.95), float3(.16, .15, .16)), 13) ADD(cyl(p - float3(-.62, 1.44, 1.95), .05, .09, .02), 13)
    ADD(ball(p - float3(.62, 1.19, 1.85), .085), 14) ADD(ball(p - float3(.45, 1.18, 1.98), .075), 14)
    """, look="""
    if (id < 1.5) m = marble(p * .9 + float3(3, 1, 0), lin(0xF1E6E2), lin(0x8A6A72), 1.1, mix(.9, .22, smoothstep(1.55, 2.0, p.y))); else if (id < 2.5) { m = boards(p, lin(0x9A5A3C), lin(0xC98A62), .16); }
    else if (id < 3.5) m = paint(p, lin(0xE59A97)); else if (id < 4.5) m = marble(p * 1.2, lin(0xF1E6E2), lin(0x8A6A72));
    else if (id < 10.5) m = marble(p * 1.1 + float3(0, 4, 1), lin(0xF3ECE8), lin(0x6E5A62), 1.2, 1.0); else if (id < 11.5) m = steel(float3(1.0, .64, .22), .12); else if (id < 12.5) m = lacquer(lin(0xB0141C), .02); else if (id < 13.5) m = lacquer(lin(0xE8B7A8), .05); else if (id < 14.5) m = lacquer(lin(0xF07A2A), .15); else m = shine(U3(44));
    """, lamp=((0, 1.70, 1.9), .12, (1.0, .72, .42)))

room("emerald-lounge", hero=(0, 2.05, .2), tall=4.5, wide=2.8, sun=(-.60, .60, .55), shape="""
    { float s = .74; float x = p.x - s * round(p.x / s); ADD(min(p.z, push(abs(box2(float2(x, p.y - 1.7), float2(.27, 1.45), .02)) - .018, p.z, .022, .01)), 1) } ADD(p.y, 2)
    ADD(cyl((p - float3(0, 1.36, .055)).xzy, .66, .028, .02), 10)
    ADD(curtain(float3(abs(p.x) - .2, p.y, p.z), .38, .085, .24, 3) + 1.2 * max(0.0, .86 - abs(p.x)), 5)
    ADD(sofa(p, float3(0, .02, 3.05), 2.35, 1.0, 1.08), 12)
    ADD(ringy(p - float3(0, .36, 2.35), .42, .018), 13) ADD(cyl(p - float3(0, .37, 2.35), .42, .012, .006), 14) for (int i = 0; i < 3; i++) { float t = i * 2.094; ADD(rod(p, float3(.36 * cos(t), .36, 2.35 + .36 * sin(t)), float3(.3 * cos(t), 0, 2.35 + .3 * sin(t)), .014), 13) }
    """, look="""
    if (id < 1.5) m = lacquer(lin(0x12402E), .12); else if (id < 2.5) { m = boards(p, lin(0x1C100B), lin(0x3A2014)); } else if (id < 5.5) m = velvet(p, lin(0x0C6B45), .9); else if (id < 10.5) m = gilt(p, float3(.86, .52, .16));
    else if (id < 12.5) { m = velvet(p, lin(0x118A55), 1.1); m.bh = .003; } else if (id < 13.5) { m = steel(float3(1.0, .64, .22), .1); if (L == 3) m.glow = float3(1.0, .56, .18) * .035 * (.3 + .7 * max(0.0, n.z + .6 * n.y)); } else m = lacquer(lin(0x101412), .02);
    """, lamp=[((-1.0, 2.0, 2.4), .16, (1.0, .74, .44)), ((0, .95, .75), .07, (1.0, .66, .34))])

room("oxblood", hero=(0, 2.05, .9), tall=4.5, wide=2.8, sun=(-.66, .56, .50), shape="""
    { float s = .16; float x = p.x - s * round(p.x / s); ADD(min(p.z, length(float2(x, p.z + .015)) - .078), 1) } ADD(p.y, 2)
    ADD(push(abs(arch2(p.xy, .50, 1.36)) - .11, p.z - .9, .17, .025), 10)
    ADD(ball(p - float3(.74, .15, 1.75), .15), 12)
    """, look="""
    if (id < 1.5) { m = paint(p, lin(0x7E121B)); m.coat = .22; m.coatrough = .50; } else if (id < 2.5) { m = lacquer(lin(0x5A0D14), .16); } else if (id < 10.5) m = lacquer(lin(0x9C121B), .012); else if (id < 11.5) m = steel(float3(.93, .92, .92), .015); else m = lacquer(lin(0xF3C9BE), .02);
    """, lamp=[((-1.15, 2.0, 2.4), .22, (1.0, .72, .50)), ((1.6, 1.0, 2.2), .12, (1.0, .45, .35))])

room("quiet-arches", hero=(0, 2.1, 1.5), tall=4.6, wide=2.9, sun=(-.62, .60, .50), shape="""
    ADD(p.z, 1) ADD(p.y, 2)
    for (int i = 0; i < 3; i++) { float w = .96 - i * .23, z = 1.5 - i * .42; float o = arch2(p.xy, w, 1.14 - .06 * i); float d = max(o, -(o + .20)); ADD(max(push(d, p.z - z, .17, .012), -p.y), 10) }
    ADD(ball(p - float3(0, .30, .62), .30), 11)
    { float3 q = p - float3(1.75, 0, 1.2); ADD(cyl(q - float3(0, .45, 0), .32, .45, .012), 10) ADD(ball(q - float3(0, 1.16, 0), .26), 11) } ADD(box(p - float3(-1.8, .3, 1.0), float3(.42, .3, .3), .012), 10)
    """, look="""
    if (id < 1.5) m = plaster(p, lin(0xC9AE92)); else if (id < 2.5) { m = travertine(p.xzy, lin(0xD9C6AC)); m.coat = .6; m.coatrough = .12; } else if (id < 10.5) m = travertine(p, lin(0xE8D8C0)); else m = plaster(p * 2, lin(0xF3E9DB), .5);
    """, lamp=[((0, 1.45, .28), .10, (1.0, .66, .36)), ((-1.3, 2.1, 2.9), .16, (1.0, .72, .46))])

room("butter-check", hero=(0, 2.05, .95), tall=4.5, wide=2.8, sun=(-.62, .60, .52), shape="""
    { float2 q = float2(p.x - 1.5 * round(p.x / 1.5), p.y - 1.9); ADD(min(p.z, push(abs(box2(q, float2(.6, 1.3), .02)) - .022, p.z, .024, .012)), 1) } ADD(box(p - float3(0, .10, 0), float3(9, .10, .03), .01), 1) ADD(p.y, 2)
    { float y = p.y - .16; float k = clamp(round(y / .27), 0.0, 5.0); float3 q = float3(p.x, y - k * .27, p.z - .95); float R = .30 - .035 * k * .6; ADD((length(float2(max(length(q.xz) - R, 0.0), q.y)) - .135) * .95, 10 + fmod(k, 2.0)) }
    ADD(ball(p - float3(0, 1.83, .95), .22), 12)
    { float3 q = p - float3(-1.55, 0, 1.0); ADD(cyl(q - float3(0, .32, 0), .36, .32, .04), 13) ADD(ball(q - float3(0, .92, 0), .28), 11) } { float3 q = p - float3(1.6, 0, 1.0); ADD(max(length(float3(q.x, q.y, q.z)) - .55, -q.y), 12) }
    """, look="""
    if (id < 1.5) m = paint(p, lin(0xEFC04F)); else if (id < 2.5) { float2 q = floor(p.xz / .42 + float2(.5, 0)); bool b = fmod(abs(q.x + q.y), 2.0) > .5; float2 g = abs(fract(p.xz / .42 + float2(.5, 0)) - .5); m = marble(p * 1.6 + float3(q.x, 0, q.y) * 3, b ? lin(0x1A1716) : lin(0xF1EADD), b ? lin(0x6A625C) : lin(0xB5A898), 1.3, .7); if (max(g.x, g.y) > .494) m.col *= .4; }
    else if (id < 10.5) m = lacquer(lin(0xF6EEDF), .03); else if (id < 11.5) m = lacquer(lin(0x17120F), .02); else if (id < 12.5) m = lacquer(lin(0xD9321E), .015); else m = lacquer(lin(0xF6EEDF), .03);
    """)

room("ombre-drape", hero=(0, 1.95, 1.0), tall=4.5, wide=2.8, sun=(-.45, .55, .70), shape="""
    ADD(curtain(p, .25, .075 * mix(1.0, .22, smoothstep(1.55, 2.35, p.y)), .25, 1), 3) ADD(p.y, 2) ADD(p.z + .6, 1)
    ADD(cyl(p - float3(0, .74, 1.0), .80, .03, .025), 10) ADD(cyl(p - float3(0, .37, 1.0), .17, .37, .02), 10) ADD(cyl(p - float3(0, .02, 1.0), .42, .02, .015), 10)
    { float3 q = p - float3(.0, .77, 1.0); ADD(cyl(q - float3(0, .02, 0), .16, .02, .015), 11) ADD(cyl(q - float3(0, .45, 0), .035, .45, .01), 11) float s = abs(length(float3(q.x, (q.y - .86) * 1.1, q.z)) - .36) - .010; ADD(max(s, -(q.y - .86)), 11) } ADD(ball(p - float3(0, 1.66, 1.0), .11), 50)
    { float3 q = p - float3(-.50, .77, 1.05); ADD(egg(q - float3(0, .13, 0), float3(.14, .13, .14)), 12) } ADD(ball(p - float3(.46, .85, 1.12), .08), 13)
    for (int i = -1; i < 2; i += 2) { float3 q = p - float3(i * 1.55, 0, 1.0); ADD(cyl(q - float3(0, .24, 0), .34, .24, .10), 13) }
    """, look="""
    if (id < 1.5) m = paint(p, lin(0xF0E8F0)); else if (id < 2.5) { m = boards(p, lin(0x3A4A78), lin(0x6A7AA8)); m.coat = .8; m.coatrough = .15; }
    else if (id < 3.5) { float k = smoothstep(2.75, .35, p.y + .12 * noise(float3(p.x * 2, p.y, 0))); m = cloth(p, mix(mix(lin(0x8C7BD6), lin(0x7FA2DC), smoothstep(0.0, .5, k)), lin(0x1D3FA0), smoothstep(.45, 1.0, k))); m.thin = .30; }
    else if (id < 10.5) m = lacquer(lin(0xB79BE0), .04); else if (id < 11.5) m = lacquer(lin(0xE8452C), .02); else if (id < 12.5) m = lacquer(lin(0xF7D9C9), .03); else if (id < 20) m = velvet(p, lin(0xE8452C)); else m = shine(U3(44));
    """, lamp=[((0, 1.66, 1.0), .11, (1.0, .74, .46)), ((-1.3, 1.9, 2.8), .16, (.80, .72, 1.0))])

room("seventies-swirl", hero=(0, 2.08, .15), tall=4.5, wide=2.8, sun=(-.62, .58, .54), shape="""
    ADD(p.z, 1) ADD(p.y, 2)
    { float a = arch2(p.xy, .92, 1.16); ADD(max(push(a, p.z - .05, .05, .03), -p.y) - .001 * noise(p * 60), 10) }
    ADD(cyl(p - float3(.10, .25, 1.55), .62, .25, .03), 11) ADD(cyl(p - float3(-.62, .16, 2.05), .42, .16, .03), 11)
    { float3 q = p - float3(.18, .5, 1.5); ADD(cyl(q - float3(0, .10, 0), .15, .10, .02), 12) ADD(ball(q - float3(0, .46, 0), .30), 50) }
    { float3 q = p - float3(-1.75, 0, .9); for (int i = 0; i < 4; i++) ADD(ringy(q - float3(0, .16 + i * .2, 0), .36 + .03 * i, .11), 13) ADD(cyl(q - float3(0, .3, 0), .4, .25, .05), 13) } { float3 q = p - float3(1.8, 0, .9); for (int i = 0; i < 4; i++) ADD(ringy(q - float3(0, .16 + i * .2, 0), .36 + .03 * i, .11), 13) ADD(cyl(q - float3(0, .3, 0), .4, .25, .05), 13) }
    """, look="""
    if (id < 1.5) m = plaster(p, lin(0x8A5A3A)); else if (id < 2.5) { m = cloth(p, lin(0x7A3E20)); m.bh = .003; }
    else if (id < 10.5) { float3 q = float3(p.xy * float2(1.1, .95), 0); float2 w = float2(noise(q * 1.5 + 4), noise(q * 1.5 + 14)); float v = noise(float3(q.xy + .62 * w, 3.3) * 1.25) + .22 * w.x; float k = fract(v * 3.1 + .15) * 6; float3 c = k < 1 ? lin(0xF3E3C3) : k < 2 ? lin(0xE9A53A) : k < 3 ? lin(0xC85A1E) : k < 4 ? lin(0x7A2A16) : k < 5 ? lin(0xE9A53A) : lin(0xF3E3C3); m = cloth(p, c); m.bs = 70; m.bh = .0013; }
    else if (id < 11.5) m = burl(p * 1.2, lin(0x3E1A0C), lin(0xA8622E)); else if (id < 12.5) m = steel(float3(1.0, .64, .22), .1); else if (id < 20) m = velvet(p, lin(0xB5702E), .7); else { float s[4] = {.0, .0, 2.0, 1.7}; float k = max(0.0, dot(n, normalize(float3(-.15, .1, 1)))); m = lacquer(lin(0xF7F1E6), .25); m.glow = float3(1.0, .70, .40) * s[L] * (.22 + .78 * k * k); }
    """, lamp=[((.18, .96, 1.5), .30, (.16, .095, .042)), ((-1.3, 2.0, 2.8), .16, (1.0, .68, .40))])

room("liquid-chrome", hero=(0, 2.05, .7), tall=4.5, wide=2.8, sun=(-.62, .60, .54), shape="""
    ADD(p.z + .25 * smoothstep(1.2, 0.0, p.y) * 0, 1) ADD(p.y, 2)
    { float2 q = p.xy - float2(0, 1.02); float a = length(q - float2(-.06, .60)) - .42; a = smin(a, length(q - float2(.32, .05)) - .40, .35); a = smin(a, length(q - float2(-.34, -.28)) - .36, .35); a = smin(a, length(q - float2(.22, -.66)) - .30, .3); a = max(a, -(length(q - float2(.0, .04)) - .10)); ADD(push(a, p.z - .70, .10, .098) - .006 * sin(p.x * 9 + 2 * sin(p.y * 5)), 10) }
    ADD(ball(p - float3(-.72, .22, 1.5), .22), 11) ADD(ball(p - float3(.78, .32, 1.35), .32), 10) ADD(ball(p - float3(.25, .10, 2.1), .10), 12)
    ADD(worm(p - float3(-1.7, 1.0, .8), .16, 5.5, .09, .98), 11) ADD(ball(p - float3(1.75, .62, .9), .62), 11)
    """, look="""
    if (id < 1.5) m = paint(p, mix(lin(0x9A9CC0), lin(0xC9B4CC), smoothstep(0.0, 3.0, p.y))); else if (id < 2.5) { m = lacquer(lin(0xB6B2C8), .10); } else if (id < 10.5) m = steel(float3(.95, .95, .97), .012); else if (id < 11.5) m = steel(float3(.95, .66, .78), .05); else m = lacquer(lin(0xE8FF5A), .02);
    """, lamp=[((-1.2, 2.0, 2.4), .24, (.95, .62, 1.0)), ((1.5, .8, 2.2), .16, (.45, .70, 1.0))])

room("shell-room", hero=(0, 2.0, .8), tall=4.4, wide=2.75, sun=(-.62, .60, .54), shape="""
    ADD(p.z, 1) ADD(p.y, 2) ADD(box(p - float3(0, 2.32, 0), float3(9, .035, .05), .02), 1)
    { float2 q = p.xy - float2(0, .62); float r = length(q), t = atan2(q.x, q.y); float n = .349; float k = clamp(round(t / n), -4.0, 4.0); float a = t - k * n; float R = 1.20; float w = r * .175;
      float lobe = length(float2(r * sin(a), min(r - R, 0.0) * 0 + max(r - R, 0.0))) ; float cr = .16 * clamp(r / 1.2, .25, 1.0); float dz = p.z - .55 - .28 * smoothstep(0.0, 1.3, r) * 0 - .22 * r * r * .35; float d = length(float2(max(abs(r * sin(a)) - w + cr * .9, 0.0), dz)) - cr; d = max(d, r - R - .17 * cos(min(abs(a) / .175, 1.0) * 1.5708)); d = max(d, -q.y - .02); ADD(d * .62, 10) }
    ADD(cyl(p - float3(0, .42, 1.05), .82, .19, .15), 11) ADD(cyl(p - float3(0, .12, 1.0), .56, .12, .02), 12)
    ADD(ball(p - float3(.44, .70, 1.55), .15), 13)
    for (int i = -1; i < 2; i += 2) { float3 q = p - float3(i * 1.75, 0, .8); ADD(cyl(q - float3(0, .5, 0), .12 + .04 * sin(q.y * 18), .5, .02), 12) ADD(ball(q - float3(0, 1.18, 0), .19), 50 + (i > 0 ? 1 : 0)) }
    """, look="""
    if (id < 1.5) m = paint(p, lin(0xD98E86)); else if (id < 2.5) { m = cloth(p, lin(0xC56A62)); m.bh = .003; } else if (id < 11.5) { m = velvet(p, lin(0xF0B0A0), .8); m.bh = .0025; } else if (id < 12.5) m = steel(float3(.95, .76, .50), .12); else if (id < 20) m = velvet(p, lin(0xB5202A)); else m = shine(id < 50.5 ? U3(44) : U3(51));
    """, lamp=[((-1.75, 1.18, .8), .19, (.42, .27, .16)), ((1.75, 1.18, .8), .19, (.42, .27, .16)), ((-.7, 2.1, 3.2), .22, (2.0, 1.40, 1.0))])

SKY = """ if (id > 8.5 && id < 9.5) { float k = clamp((p.y + 1) / 8, 0.0, 1.0); float3 a = L == 0 ? lin(0xF3C2B4) : L == 1 ? lin(0x9CCBEA) : L == 2 ? lin(0xF79A6A) : lin(0x1A2552), b = L == 0 ? lin(0x7D97CC) : L == 1 ? lin(0x2F7CC8) : L == 2 ? lin(0x6A4E94) : lin(0x070B20); m.col = 0; m.glow = mix(a, b, pow(k, .8)) * (L == 3 ? .8 : 1.15); return m; } """

room("sunset-steps", hero=(0, 2.05, .6), tall=4.6, wide=2.9, sun=(-.86, .50, .42), window=None, lights={i: dict(room=c) for i, c in enumerate(((.34, .34, .48), (.36, .44, .58), (.34, .24, .34), (.035, .045, .09)))}, shape="""
    ADD(p.z + 7, 9) ADD(p.y, 2)
    { float w = box(p - float3(0, .80, -.1), float3(9, .95, .16), .025); w = max(w, -max(box2(p.xy - float2(.52, .95), float2(.30, .62), .01), -2.0)); ADD(w, 15) } ADD(ball(p - float3(0, 1.90, -.1), .155), 11)
    ADD(box(p - float3(-1.95, .52, .55), float3(.85, .52, .5), .01), 3) 
    for (int i = 0; i < 5; i++) ADD(box(p - float3(-.60 + .0 * i, .10 + .10 * i, 2.35 - .40 * i), float3(.46, .10 + .10 * i, .22), .02), 10)
    ADD(box(p - float3(.28, .32, 1.55), float3(.44, .32, .30), .01), 4) ADD(ball(p - float3(.30, .86, 1.52), .22), 11)
    ADD(box(p - float3(1.75, .7, .8), float3(.55, .7, .4), .01), 4)
    """, look=SKY + """ if (id > 14.5 && id < 15.5) id = 1;
    if (id < 1.5) m = plaster(p, lin(0xE8577A), 1.7); else if (id < 2.5) m = plaster(p, lin(0xD98A5E), 1.7); else if (id < 3.5) m = plaster(p, lin(0xF0722E), 1.7); else if (id < 4.5) m = plaster(p, lin(0x6C3FA0), 1.7); else if (id < 10.5) m = plaster(p, n.y > .6 ? lin(0xFFC05A) : lin(0xE4812C), 1.2); else { m = plaster(p, lin(0xF7E7D3), .5); if (L == 3) m.col *= mix(float3(.26, .25, .34), float3(1.0, 1.0, 1.04), smoothstep(-.35, .75, dot(n, normalize(float3(-.70, .50, .50))))); }
    """, lamp=[((.52, .5, -.75), .12, (1.0, .62, .34)), ((-.2, 1.9, 3.0), .16, (1.0, .66, .46))])

room("olive-linen", hero=(0, 2.0, .75), tall=4.5, wide=2.8, sun=(-.64, .58, .52), shape="""
    { float s = .52; float x = p.x - s * round(p.x / s); ADD(min(p.z, box(float3(x, p.y, p.z), float3(.022, 9, .016), .004)), 1) } ADD(box(p - float3(0, .98, 0), float3(9, .03, .035), .008), 1) ADD(p.y, 2)
    ADD(box(p - float3(0, .62, .55), float3(1.05, .035, .30), .015), 10) ADD(box(p - float3(0, .30, .55), float3(1.0, .28, .27), .02), 10) { float s = .115; float x = p.x - s * round(p.x / s); if (abs(p.x) < 1.03) ADD(length(float2(x, p.z - .82)) - .055 + max(0.0, abs(p.y - .30) - .27), 10) }
    { float3 q = p - float3(0, .655, .60); ADD(smin(ball(q - float3(0, .17, 0), .19), cyl(q - float3(0, .45, 0), .07, .16, .01), .12), 11) ADD(pleats(q - float3(0, .97, 0), .52, .32, .25, 46, .010), 12) ADD(cyl(q - float3(0, .70, 0), .020, .13, .004), 14) } ADD(ball(p - float3(0, 1.58, .60), .10), 50)
    ADD(egg(p - float3(-.66, .82, .62), float3(.13, .17, .13)), 13) ADD(cyl(p - float3(.66, .70, .62), .20, .045, .02), 14) ADD(ball(p - float3(.62, .80, .62), .06), 15) ADD(ball(p - float3(.73, .80, .64), .055), 15)
    """, look="""
    if (id < 1.5) m = paint(p, lin(0x6E7038)); else if (id < 2.5) { m = boards(p, lin(0x4A2A16), lin(0x7E4E2A)); } else if (id < 10.5) m = wood(p, lin(0x5A3016), lin(0x9A5E30)); else if (id < 11.5) m = lacquer(lin(0xA5531E), .05); else if (id < 12.5) { m = cloth(p, lin(0xF1E4C8)); m.thin = .5; } else if (id < 13.5) m = lacquer(lin(0xE9DDBE), .12); else if (id < 14.5) m = steel(float3(1.0, .64, .22), .14); else if (id < 20) m = lacquer(lin(0xD9A52E), .2); else m = shine(U3(44));
    """, lamp=[((0, 1.58, .60), .10, (1.0, .72, .42)), ((-1.3, 2.0, 2.9), .14, (.9, .74, .46))])

room("amber-glass", hero=(0, 2.05, 1.0), tall=4.5, wide=2.8, sun=(-.64, .56, .52), shape="""
    { float s = .30; float x = p.x - s * round(p.x / s); ADD(min(p.z, box(float3(x, p.y, p.z), float3(.105, 9, .035), .03)), 1) } ADD(p.y, 2)
    ADD(cyl(p - float3(0, .10, 1.0), .44, .10, .02), 11) ADD(rod(p, float3(0, .30, 1.0), float3(0, 1.90, 1.0), .085), 50)
    if (clear) { float3 q = p - float3(0, 0, 1.0); float g = min(ball(q - float3(0, .52, 0), .34), min(egg(q - float3(0, 1.08, 0), float3(.44, .23, .44)), min(ball(q - float3(0, 1.52, 0), .22), egg(q - float3(0, 1.86, 0), float3(.30, .155, .30))))); ADD(max(g, -(length(q.xz) - .10)), 10) }
    ADD(cyl(p - float3(-1.6, .33, 1.0), .42, .33, .04), 12) ADD(cyl(p - float3(1.65, .5, .9), .34, .5, .04), 12) if (clear) { ADD(ball(p - float3(-1.6, .92, 1.0), .25), 13) ADD(ball(p - float3(1.65, 1.26, .9), .25), 10) }
    """, look="""
    if (id < 1.5) m = paint(p, lin(0xC49872)); else if (id < 2.5) { m = lacquer(lin(0x6E4226), .06); } else if (id < 10.5) { m = glassy(float3(.96, .50, .12)); float s[4] = {.05, .02, .10, .10}; m.glow = float3(1.0, .42, .08) * s[L]; } else if (id < 11.5) m = steel(float3(1.0, .64, .22), .10); else if (id < 12.5) m = travertine(p, lin(0xC9A88A)); else if (id < 13.5) m = glassy(float3(.35, .50, .16)); else { float k = pow(max(0.0, n.z), 1.6); float s[4] = {.55, .28, 1.0, 1.0}; m.col = lin(0xFFE2B4) * .6; m.rough = 1; m.glow = float3(1.0, .56, .22) * (L == 1 ? .9 : 3.2 * s[L]) * (.12 + .88 * k) * (.55 + .45 * smoothstep(.95, .1, abs(p.y - 1.1))); }
    """, lamp=[((0, 1.05, 1.0), .16, (.62, .33, .12)), ((-1.1, 2.0, 2.9), .2, (1.0, .66, .38))])

room("lilac-squiggle", hero=(0, 2.08, .9), tall=4.6, wide=2.9, sun=(-.62, .58, .54), shape="""
    ADD(p.z, 1) ADD(p.y, 2)
    ADD(worm(p - float3(0, 1.02, .9), .34, 5.2, .155, .9), 10)
    ADD(cyl(p - float3(0, .06, .9), .56, .06, .03), 11) 
    ADD(egg(p - float3(-.68, .28, 1.75), float3(.32, .28, .32)), 12) ADD(ball(p - float3(.72, .17, 1.65), .17), 10)
    ADD(worm(p - float3(-1.75, .85, .9), .16, 7.0, .08, .85), 12) ADD(worm(p - float3(1.75, .85, .9), .16, 7.0, .08, .85), 13)
    """, look="""
    if (id < 1.5) m = paint(p, lin(0xB49AE2)); else if (id < 2.5) { m = lacquer(lin(0xA88AD8), .14); } else if (id < 10.5) m = lacquer(lin(0xC4101E), .012); else if (id < 11.5) m = lacquer(lin(0xF6EAF0), .04); else if (id < 12.5) m = lacquer(lin(0xF7A8C4), .03); else m = lacquer(lin(0xF6EAF0), .03);
    """, lamp=[((-1.15, 1.9, 2.4), .22, (1.0, .66, .70)), ((1.4, .8, 2.3), .14, (.70, .60, 1.0))])

room("onyx-glow", hero=(0, 2.1, .3), tall=4.5, wide=2.8, sun=(-.64, .56, .52), shape="""
    ADD(p.z, 1) ADD(p.y, 2)
    { float a = length((p.xy - float2(0, 1.12)) * float2(1, 1)) - .98; ADD(push(a, p.z - .22, .05, .01), 10) ADD(push(abs(a) - .025, p.z - .22, .075, .01), 11) }
    ADD(box(p - float3(0, .24, 1.2), float3(1.25, .24, .36), .01), 12) ADD(ball(p - float3(-.42, .76, 1.2), .28), 13) ADD(cyl(p - float3(.40, .74, 1.2), .10, .26, .02), 14) ADD(cyl(p - float3(.40, 1.02, 1.2), .15, .02, .01), 14)
    ADD(box(p - float3(-1.9, .9, .6), float3(.3, .9, .3), .01), 12) ADD(box(p - float3(1.9, .9, .6), float3(.3, .9, .3), .01), 12)
    """, look="""
    if (id < 1.5) m = plaster(p, L == 1 ? lin(0xC4A488) : L == 3 ? lin(0x33241C) : lin(0x8A6A54)); else if (id < 2.5) { m = L == 1 || L == 0 ? marble(p, lin(0x5A4436), lin(0xC89A68), 1.1, .8) : marble(p, lin(0x1C1512), lin(0x9A6A3A), 1.1, .8); } else if (id < 10.5) { float3 q = p * float3(1.0, 1.5, 1); float w = fbm(q * 1.3 + 3); float b = fbm(float3(q.x * .7 + w * 1.6, q.y * 3.4 + w * 2.6, 2)); float3 c = mix(lin(0xF6C878), lin(0xC8641C), smoothstep(-.25, .35, b)); c = mix(c, lin(0x5A1E0A), vein(q + 3, 1.7, .05) * .8); c = mix(c, lin(0xFFF0CC), smoothstep(.18, .42, fbm(q * 2 + 11)) * .7); m.col = c * .5; m.coat = 1; m.coatrough = .03; float s[4] = {.50, .22, 1.1, 1.0}; m.glow = c * s[L]; }
    else if (id < 11.5) m = steel(float3(1.0, .64, .22), .1); else if (id < 12.5) m = marble(p, lin(0x1C1512), lin(0x9A6A3A), 1.3, .9); else if (id < 13.5) m = lacquer(lin(0x0E0B0A), .015); else m = steel(float3(1.0, .64, .22), .08);
    """, lamp=[((-1.0, 2.0, 2.6), .14, (.8, .52, .30)), ((0, 1.1, .75), .16, (.30, .18, .07))])

room("pool-house", hero=(0, 2.05, -.2), tall=4.6, wide=2.9, eye=1.75, sun=(-.55, .66, .50), window=None, lights={i: dict(room=c, **({"lamps": [((0, 1.5, -1.2), .15, (1.0, .66, .42)), ((.52, .16, 1.5), .30, (.12, .070, .022)), ((0, 1.84, .14), .09, (.06, .037, .012))]} if i == 3 else {}))
     for i, c in enumerate(((.34, .34, .48), (.36, .46, .60), (.34, .24, .34), (.035, .045, .09)))}, shape="""
    ADD(p.z + 7, 9)
    { float w = box(p - float3(0, .80, -.35), float3(9, .95, .15), .02); float a = arch2(p.xy - float2(0, .1), .44, .88); w = max(w, -a); ADD(w, 15) } ADD(ball(p - float3(0, 1.90, -.35), .155), 11)
    { float f = max(p.y, -box(p - float3(0, -.6, 2.95), float3(1.75, 1.0, 2.45), .02)); ADD(max(f, -1.0 - p.y - 9), 2) ADD(max(p.y + .95, -9.0), 3) } for (int i = 0; i < 4; i++) ADD(box(p - float3(-.55, -.55 - .20 * i, .62 + .28 * i), float3(.62, .40, .16), .006), 3)
    if (clear) ADD(max(p.y + .13 + .010 * noise(float3(p.x * 3.4, p.z * 3.4, 1)) + .005 * noise(float3(p.x * 8, p.z * 8, 5)), box(p - float3(0, -.6, 2.95), float3(1.76, 1.2, 2.46), .02)) * .8, 10)
    ADD(ball(p - float3(.52, .16, 1.5), .29), 11) ADD(rod(p, float3(.86, -.4, .75), float3(.86, .62, .62), .022), 12) ADD(rod(p, float3(.86, .62, .62), float3(.86, .55, .2), .022), 12) ADD(rod(p, float3(.86, .55, .2), float3(.86, 0, .15), .022), 12)
    """, look=SKY + """ if (id > 14.5 && id < 15.5) id = 1;
    if (id < 1.5) m = plaster(p, lin(0xF08C86)); else if (id < 2.5) { m = travertine(p.xzy, lin(0xF2DCC6)); } else if (id < 3.5) { float3 q = p / .085; float3 g = abs(fract(q) - .5); float3 w = abs(n); float e = w.x > .5 ? max(g.y, g.z) : w.y > .5 ? max(g.x, g.z) : max(g.x, g.y); float k = h1(floor(q + n * .3)); m = lacquer(mix(lin(0x1FA7A8), lin(0x5CD0C6), k), .06); if (e > .46) m = paint(p, lin(0xDDEDE6)); if (L == 3) m.glow = m.col * .30; } else if (id < 10.5) m = glassy(float3(.62, .90, .92)); else if (id < 11.5) { m = lacquer(lin(0xF6C52E), .10); if (L == 3) { bool top = p.y > 1.2; float3 c = top ? float3(0, 1.90, -.35) : float3(.52, .16, 1.5); float k = max(0.0, dot(normalize(p - c), normalize(float3(0, 1.75, 8.8) - c))); m.col = lin(0xE89A2A); m.glow = mix(float3(1.0, .30, .03), float3(1.0, .60, .17), k) * (top ? .42 : .75) * (.22 + .95 * k * k); } } else m = steel(float3(.95, .95, .95), .06);
    """, lamp=[((0, 1.5, -1.2), .15, (1.0, .66, .42)), ((-1.2, 2.2, 3.4), .15, (.8, .62, .62))])

room("moss-and-concrete", hero=(0, 2.05, .8), tall=4.5, wide=2.8, sun=(-.62, .60, .52), window=dict(kind=2, at=6.0, size=(1.3, 1.7), bars=(1, 1), on=(0, 1.2, .8), leaves=.75), shape="""
    { float2 g = float2(p.x - 1.2 * round(p.x / 1.2), p.y - 1.5 * round(p.y / 1.5)); float s = min(.6 - abs(g.x), .75 - abs(g.y)); ADD(p.z + .006 * smoothstep(.012, 0.0, s), 1) } ADD(p.y, 2)
    { float r = length(p.xy - float2(0, 1.04)); ADD(push(abs(r - .80) - .21, p.z - .8, .22, .012), 10) }
    { float3 q = p - float3(0, .52, .8); ADD((egg(q, float3(.44, .30, .24)) - .035 * noise(p * 9) - .016 * noise(p * 30)) * .7, 11) } { float3 q = p - float3(-.62, .22, 1.75); ADD((egg(q, float3(.36, .24, .30)) - .03 * noise(p * 9) - .014 * noise(p * 32)) * .7, 11) }
    ADD(egg(p - float3(.62, .16, 1.75), float3(.27, .17, .22)) - .01 * noise(p * 5), 12)
    ADD(box(p - float3(-1.8, .55, .8), float3(.36, .55, .3), .01), 10) ADD((egg(p - float3(-1.8, 1.2, .8), float3(.34, .24, .30)) - .03 * noise(p * 9) - .014 * noise(p * 32)) * .7, 11) ADD(box(p - float3(1.85, .3, .8), float3(.5, .3, .3), .01), 10)
    """, look="""
    if (id < 1.5) { m = plaster(p, lin(0x8E918F), 1.2); float2 g = float2(p.x - .6 * round(p.x / .6), p.y - .75 * round(p.y / .75) ); m.col *= 1 - .5 * smoothstep(.026, .018, length(g - float2(.0, .37))) * 0; } else if (id < 2.5) { m = plaster(p, lin(0x7E817F), .8); m.coat = .7; m.coatrough = .18; } else if (id < 10.5) { m = plaster(p, lin(0xB9BAB4), 1.4); float pit = smoothstep(.62, .75, noise(p * 26)); m.col *= 1 - .5 * pit; }
    else if (id < 11.5) { m.col = mix(lin(0x2E5A1E), lin(0x8DB53C), clamp(.5 + .8 * noise(p * 14) + .4 * noise(p * 50), 0.0, 1.0)); m.sheen = lin(0x9CC850) * .3; m.bs = 40; m.bh = .02; } else m = plaster(p * 2, lin(0x4A4D4E), 1);
    """, lamp=[((0, .80, .45), .06, (1.0, .74, .46)), ((-1.2, 2.0, 2.7), .18, (1.0, .78, .56))])

room("paper-moon", hero=(0, 2.05, .8), tall=4.5, wide=2.8, sun=(-.62, .58, .54), lights={3: dict(lamps=[((-1.2, 2.0, 2.8), .16, (.55, .41, .25)), ((0, 1.80, .8), .28, (.085, .058, .032)), ((0, .52, .8), .49, (.036, .025, .014))])}, shape="""
    { float s = .085; float x = p.x - s * round(p.x / s); ADD(max(min(p.z + .004, box(float3(x, p.y, p.z), float3(.026, 9, .03), .006)), p.y - 1.30), 1) } ADD(p.z + .01, 5) ADD(box(p - float3(0, 1.315, .02), float3(9, .020, .042), .006), 11) ADD(p.y, 2)
    { float3 q = p - float3(0, .52, .8); float r = length(q); ADD((abs(r - .46) - .006 - .006 * pow(abs(cos(q.y * 42)), 6.0)) * .8, 10) } { float3 q = p - float3(0, 1.24, .8); ADD((abs(length(q * float3(1, 1.35, 1)) - .42) - .006 - .006 * pow(abs(cos(q.y * 48)), 6.0)) * .7, 10) } { float3 q = p - float3(0, 1.80, .8); ADD((abs(length(q) - .25) - .005 - .005 * pow(abs(cos(q.y * 60)), 6.0)) * .8, 10) }
    ADD(cyl(p - float3(0, .03, .8), .34, .03, .01), 11)
    ADD(box(p - float3(-.0, .06, 2.2), float3(1.5, .06, .5), .02), 11) ADD(egg(p - float3(.55, .24, 2.2), float3(.16, .12, .16)), 12)
    for (int i = -1; i < 2; i += 2) { float3 q = p - float3(i * 1.7, .53, .8); ADD(cyl(q + float3(0, .50, 0), .22, .03, .01), 11) ADD((abs(length(q * float3(1, .8, 1)) - .40) - .006 - .006 * pow(abs(cos(q.y * 42)), 6.0)) * .7, 10) }
    """, look="""
    if (id < 1.5) { float i = round(p.x / .085), v = h1(float3(i + 200, 3, 5)), x = p.x - .085 * i, up = clamp((p.y - .9) / 1.5, 0.0, 1.0); float g = fbm(float3(x * 34 + v * 50, p.y * .22 + v * 9, v * 31)), f = noise(float3(x * 420, p.y * 5 + v * 40, v * 13));
        m.col = mix(lin(0x8A5A34), lin(0xC08A56), clamp(.5 + (1 - .5 * up) * (.44 * (v - .5) + .55 * g), 0.0, 1.0)) * (1 + .06 * f); m.rough = .5; m.coat = .5; m.coatrough = .25; } else if (id < 2.5) { m = cloth(p, lin(0xB9A88C)); m.bh = .004; } else if (id < 5.5) m = plaster(p, lin(0xB07A50), .6); else if (id < 10.5) { m.col = lin(0xF7EEDC) * (1 + .07 * fbm(p * 9)); m.thin = .5; m.rough = 1; float s[4] = {.10, .0, .26, .27}; float3 c = float3(0, p.y < .99 ? .52 : (p.y < 1.55 ? 1.24 : 1.80), .8); if (abs(p.x) > 1) c = float3(sign(p.x) * 1.7, .53, .8); float k = max(0.0, dot(normalize(p - c), n)); m.glow = float3(1.0, .74, .44) * s[L] * (.55 + .75 * k) * (1 + .12 * fbm(p * 9)); } else if (id < 11.5) m = wood(p, lin(0x2A1810), lin(0x4A2C1A)); else m = lacquer(lin(0x2B3A34), .15);
    """, lamp=[((-1.2, 2.0, 2.8), .16, (1.0, .74, .46)), ((0, 1.2, 1.7), .10, (1.0, .70, .40))])

room("cloud-chair", hero=(0, 1.95, .8), tall=4.4, wide=2.75, sun=(-.62, .60, .54), shape="""
    ADD(p.z, 1) ADD(p.y, 2) ADD(box(p - float3(0, .12, 0), float3(9, .12, .03), .01), 1)
    { float3 q = p - float3(0, 0, .95); float a = box(float3(q.x, rot((q - float3(0, 1.12, -.26)).yz, -.14)), float3(.66, .56, .19), .185); float e = abs(q.x) - .70; float arm = box(float3(e, q.y - .60, q.z - .10), float3(.185, .40, .50), .18); float seat = box(q - float3(0, .52, .18), float3(.56, .20, .50), .17); a = smin(a, arm, .10); a = smin(a, box(q - float3(0, .32, .06), float3(.74, .14, .50), .13), .06); a = smin(a, seat, .035); float3 k = cells(p * 34); ADD((a - .012 * (.8 - k.x)) * .75, 10) }
    ADD(cyl(p - float3(-.40, .11, .95), .07, .11, .02), 11) ADD(cyl(p - float3(.40, .11, .95), .07, .11, .02), 11)
    ADD(ball(p - float3(.20, .90, 1.02), .185), 12)
    ADD(cyl(p - float3(-1.7, .28, 1.1), .42, .28, .05), 13) ADD(ball(p - float3(1.7, .40, 1.0), .40), 12) ADD(ball(p - float3(-1.7, .72, 1.1), .16), 12)
    """, look="""
    if (id < 1.5) m = plaster(p, lin(0xB79C86)); else if (id < 2.5) { m = cloth(p, lin(0xC9B09A)); m.bh = .004; } else if (id < 10.5) { m.col = lin(0xF5EDE0); m.sheen = lin(0xF5EDE0) * .35; } else if (id < 11.5) m = wood(p.yxz, lin(0x3A2012), lin(0x6A3C20)); else if (id < 12.5) m = velvet(p, lin(0xC8542A)); else m = marble(p * 1.6, lin(0xE0A898), lin(0x7A2E2A), 1.3);
    """)

room("burl-and-black", hero=(0, 2.05, .9), tall=4.5, wide=2.8, sun=(-.64, .56, .52), shape="""
    { float s = 1.0; float x = p.x - s * round(p.x / s); ADD(p.z + .012 * smoothstep(.008, 0.0, .5 - abs(x)), 1) } ADD(p.y, 2)
    ADD(box(p - float3(0, .74, .9), float3(1.0, .035, .34), .012), 10) ADD(box(p - float3(-.78, .36, .9), float3(.05, .36, .30), .01), 10) ADD(box(p - float3(.78, .36, .9), float3(.05, .36, .30), .01), 10)
    { float3 q = p - float3(0, .775, .9); ADD(cyl(q - float3(0, .02, 0), .17, .02, .01), 11) ADD(cyl(q - float3(0, .45, 0), .02, .45, .005), 11) float s = abs(length(q - float3(0, .80, 0)) - .475) - .008; ADD(max(s, -(q.y - .80)), 11) } ADD(ball(p - float3(0, 1.62, .9), .10), 50)
    ADD(ball(p - float3(-.60, .90, .95), .125), 12) ADD(box(p - float3(.56, .81, .92), float3(.20, .03, .15), .006), 13) ADD(box(p - float3(.55, .865, .92), float3(.17, .025, .13), .006), 14)
    """, look="""
    if (id < 1.5) { float k = round(p.x); float3 q = float3(p.x - k, p.y, p.z); m = burl(q * float3(.62, .62, 0) + float3(k * 3.7, k * 2.3, .3 + k * 1.9), lin(0x6A3614), lin(0x844A22)); m.coatrough = .10; } else if (id < 2.5) { m = lacquer(lin(0x4A3024), .20); } else if (id < 10.5) { m = lacquer(lin(0x1E1917), .10); m.sheen = lin(0x6A5648) * .5; } else if (id < 11.5) m = steel(float3(1.0, .64, .22), .09); else if (id < 12.5) m = lacquer(lin(0xC43A1C), .02); else if (id < 13.5) m = cloth(p, lin(0xE9DCC4)); else if (id < 20) m = cloth(p, lin(0x1E4A46)); else m = shine(U3(44));
    """, lamp=[((0, 1.62, .9), .10, (1.0, .70, .40)), ((-1.2, 2.0, 2.9), .14, (1.0, .70, .44))])

room("plum-theater", hero=(0, 2.05, 1.0), tall=4.5, wide=2.8, sun=(-.62, .58, .54), shape="""
    ADD(curtain(p, .28, .12, .34, 7), 1) ADD(p.y, 2)
    ADD(cyl(p - float3(0, .03, 1.0), .30, .03, .015), 10) ADD(cyl(p - float3(0, .83, 1.0), .018, .83, .005), 10) ADD(rod(p, float3(0, .95, 1.0), float3(-.42, 1.18, 1.0), .014), 10) ADD(rod(p, float3(0, .70, 1.0), float3(.44, .86, 1.0), .014), 10)
    ADD(ball(p - float3(0, 1.84, 1.0), .21), 50) ADD(ball(p - float3(-.46, 1.36, 1.0), .19), 51) ADD(ball(p - float3(.48, 1.03, 1.0), .175), 52)
    ADD(sofa(p, float3(0, .0, 3.6), 2.1, 1.05, .9), 11)
    """, look="""
    if (id < 1.5) m = velvet(p, lin(0x74205E), 1.1); else if (id < 2.5) { m = lacquer(lin(0x6A2A58), .20); } else if (id < 10.5) m = steel(float3(1.0, .64, .22), .08); else if (id < 20) m = velvet(p, lin(0xC22A62), 1.0); else { float s[4] = {.0, .0, 2.0, 1.7}; float k = max(0.0, dot(n, normalize(float3(-.15, .1, 1)))); m = lacquer(lin(0xF7F1E6), .25); m.glow = float3(1.0, .70, .40) * s[L] * (.22 + .78 * k * k); }
    """, lamp=[((0, 1.84, 1.0), .21, (.26, .165, .095)), ((-.46, 1.36, 1.0), .19, (.26, .165, .095)), ((.48, 1.03, 1.0), .175, (.26, .165, .095))])

room("stripe-pop", hero=(0, 2.05, .9), tall=4.5, wide=2.8, sun=(-.62, .60, .52), shape="""
    ADD(p.z, 1) ADD(p.y, 2)
    ADD(cyl(p - float3(0, .30, .9), .62, .30, .02), 10) { float3 q = p - float3(0, .60, .9); float k = clamp(q.y / .62, 0.0, 1.0); ADD(max((length(q.xz) - mix(.46, .15, k)) * .88, abs(q.y - .31) - .31), 11) } ADD(ball(p - float3(0, 1.63, .9), .42), 12)
    { float3 q = p - float3(-.72, .22, 1.75); ADD(box(float3(rot(q.xz, .5), q.y).xzy, float3(.22, .22, .22), .02), 13) } { float3 q = p - float3(.74, 0, 1.7); ADD(max(length(q) - .33, -q.y), 14) }
    { float3 q = p - float3(-1.75, .6, .8); ADD(box(q, float3(.28, .6, .28), .02), 13) ADD(ball(q - float3(0, .85, 0), .25), 11) } { float3 q = p - float3(1.75, .75, .8); ADD(cyl(q, .30, .75, .02), 14) ADD(cyl(q - float3(0, .80, 0), .40, .06, .03), 12) }
    """, look="""
    if (id < 1.5) { float k = fract(p.x / .52 + .25); m = paint(p, mix(lin(0x2A63C4), k < .5 ? lin(0x2A63C4) : lin(0x6E9BE0), mix(1.0, .14, smoothstep(1.25, 2.1, p.y)))); } else if (id < 2.5) { m = lacquer(lin(0xF0B8B4), .16); } else if (id < 10.5) m = lacquer(lin(0xF7F1E6), .04); else if (id < 11.5) m = lacquer(lin(0xF7C21E), .03); else if (id < 12.5) m = lacquer(lin(0xE2331C), .015); else if (id < 13.5) m = lacquer(lin(0x1F8A5A), .04); else m = lacquer(lin(0xF27AA4), .04);
    """)

room("glass-block", hero=(0, 2.05, .8), tall=4.5, wide=2.8, sun=(-.62, .58, .54), shape="""
    ADD(p.z, 1) ADD(p.y, 2)
    { float t = clamp(atan2(p.x, .8 + 1.4 - p.z), -.62, .62); (void) t; float s = .205; float2 c = float2(clamp(round(p.x / s), -4.0, 4.0), clamp(round((p.y - .125) / s), 0.0, 9.0)); float3 q = float3(p.x - c.x * s, p.y - .125 - c.y * s, p.z - .8); if (clear) { float w = .0022 * sin(q.x * 70) * sin(q.y * 70); ADD(box(q, float3(.092, .092, .055), .018) - w, 10) }
      float2 e = abs(q.xy); ADD(max(max(.0945 - max(e.x, e.y), max(e.x, e.y) - .1035), abs(q.z) - .05), 11) }
    ADD(push(box2(p.xy - float2(0, 1.02), float2(.93, 1.055), .02), p.z - .715, .01, .005), 9.4)
    ADD(cyl(p - float3(-.15, .32, 2.0), .60, .035, .03), 12) ADD(cyl(p - float3(-.15, .15, 2.0), .30, .15, .02), 12) ADD(ball(p - float3(.05, .51, 2.0), .155), 13)
    ADD(cyl(p - float3(-1.75, .45, .9), .36, .45, .16), 13) ADD(cyl(p - float3(1.75, .45, .9), .36, .45, .16), 13)
    """, look="""
    if (id < 1.5) m = paint(p, lin(0x3C5F78)); else if (id < 2.5) { m = lacquer(lin(0x9C6A60), .10); } else if (id < 9.7) { float k = clamp(p.y / 2.0 + .15 * noise(p * 1.4), 0.0, 1.0); float3 c = mix(mix(lin(0xFF5A3C), lin(0xFF9E9A), smoothstep(0.0, .5, k)), lin(0x6FB4FF), smoothstep(.45, 1.0, k)); float s[4] = {.9, .75, 1.5, 1.35}; m.col = 0; m.glow = c * s[L]; } else if (id < 10.5) m = glassy(float3(.86, .95, .95)); else if (id < 11.5) m = paint(p, L == 3 ? lin(0x4A3A4C) : lin(0xE8E4DE)); else if (id < 12.5) m = steel(float3(.93, .93, .95), .06); else m = lacquer(lin(0xF2552C), .03);
    """, lamp=[((-1.2, 2.0, 2.6), .16, (1.0, .72, .56)), ((0, 1.0, 1.5), .22, (.10, .055, .055))])

room("mint-terrazzo", hero=(0, 2.05, .9), tall=4.5, wide=2.8, sun=(-.62, .60, .52), shape="""
    ADD(p.z, 1) ADD(p.y, 2) ADD(box(p - float3(0, .10, 0), float3(9, .10, .04), .01), 1)
    ADD(box(p - float3(0, .27, .9), float3(.95, .27, .36), .02), 10) { float2 q = p.xy - float2(0, .55); ADD(push(max(length(q) - .76, -q.y), p.z - .9, .15, .015), 10) ADD(push(length(q - float2(0, 1.13)) - .37, p.z - .9, .10, .015), 11) }
    ADD(cyl(p - float3(-.66, .70, 1.10), .10, .16, .02), 12) ADD(ball(p - float3(.68, .68, 1.08), .13), 13) ADD(cyl(p - float3(.55, .14, 1.9), .34, .14, .03), 12)
    ADD(box(p - float3(-1.8, .7, .8), float3(.32, .7, .3), .02), 10) ADD(ball(p - float3(-1.8, 1.66, .8), .26), 13) { float2 q = p.xy - float2(1.8, 0); ADD(push(max(length(q) - .62, -q.y), p.z - .8, .15, .015), 11) }
    """, look="""
    if (id < 1.5) m = paint(p, lin(0x7CC4AA)); else if (id < 2.5) { m = lacquer(terrazzo(p * .8, lin(0xF1E9DE), lin(0xE58A6A), lin(0x2E7D6A), lin(0x2A2A32)), .08); } else if (id < 10.5) { m = lacquer(terrazzo(p, lin(0xF4ECE2), lin(0xE58A6A), lin(0x2E7D6A), lin(0x2A2A32)), .08); } else if (id < 11.5) m = lacquer(lin(0xF08A5C), .05); else if (id < 12.5) m = lacquer(lin(0x1F6B58), .05); else m = lacquer(lin(0xF6C0B0), .04);
    """)


# ---- Nights that are nights: about a stop darker, cool in the shadows, and one warm lamp that stays
def night(ident, *lamps, **k):
    ROOMS[ident].setdefault("lights", {})[3] = dict(power=.22, room=(.016, .021, .042), much=.17, lamps=list(lamps), **k)


night("quiet-arches", ((0, 1.45, .28), .1, (1.0, .62, .32)))
night("liquid-chrome", ((-1.2, 2.0, 2.4), .20, (.70, .42, .25)))
night("shell-room", ((-1.75, 1.18, .8), .19, (.42, .25, .13)), ((1.75, 1.18, .8), .19, (.42, .25, .13)), ((-.7, 2.1, 3.2), .22, (.42, .27, .19)))
night("lilac-squiggle", ((-1.15, 1.9, 2.4), .20, (.46, .27, .16)))
