"""Blue Studio: thick models of glossy plastic, as toys for a studio: a white shell, a sky blue heart, black parts, now and then red, yellow or green.
A thing: (shape, look of its own ids from 40 on). Ids 10 to 18 are the same stuff in every thing."""

STUFF = """
static Look plastic(uint c, float3 n, float own) { Look m; m.col = lin(c); m.coat = 1; m.coatrough = .07; m.glow = lin(c) * own; float3 t = turned(n); m.glow += float3(.10, .11, .13) * smoothstep(.55, .95, t.y * .75 + t.z * .45); return m; }
static Look stuff(float id, float3 p, float3 n) { Look m; int k = int(id + .5);
    if (k == 10) { m = plastic(0xE9EEF6, n, .0); m.glow = float3(.075, .095, .135); }          // white shell, its shade a little blue
    else if (k == 11) m = plastic(0x1C9BFF, n, .16);                                             // sky blue
    else if (k == 12) { m.col = float3(.014, .015, .019); m.coat = 1; m.coatrough = .07; m.glow = float3(.006, .007, .010); }  // black
    else if (k == 13) m = plastic(0xFF3B34, n, .14);
    else if (k == 14) m = plastic(0xFFC21A, n, .14);
    else if (k == 15) m = plastic(0x2FC25B, n, .14);
    else if (k == 16) { m.col = float3(.004, .007, .018); m.coat = 1; m.coatrough = .012; m.glow = float3(.004, .016, .050); }  // a lens
    else if (k == 17) m = plastic(0x0B62DE, n, .14);                                             // deeper blue
    else if (k == 18) m = plastic(0xB9C6D8, n, .06);                                             // gray of the shell's inner parts
    return m; }
// a groove where two halves of a shell meet
static float seam(float d, float z, float at) { return d + .014 * exp(-(z - at) * (z - at) * 9000); }
"""

THINGS = {
    # A thick handset, white outside, blue where one listens and speaks
    "phone": ("""
    float3 q = float3(rot(p.xy, -.70), p.z); float t = clamp(q.x, -.62, .62); float y = q.y - .30 + .52 * q.x * q.x; ADD((length(float3(q.x - t, y, q.z)) - .235) * .80, 10)
    for (int i = -1; i < 2; i += 2) { float3 s = q - float3(.74 * i, -.06, 0); s = float3(rot(s.xy, -.24 * i), s.z); ADD(cyl(s - float3(0, .06, 0), .345, .22, .12), 10) ADD(cyl(s + float3(0, .19, 0), .315, .060, .03), 12) ADD(cyl(s + float3(0, .28, 0), .285, .075, .055), 11) }
    ADD(box(float3(rot(q.xy - float2(0, .30), 0.0), q.z - .215), float3(.25, .070, .050), .045), 11)
""", ""),
    # A thick speech bubble with three round buttons
    "messages": ("""
    float2 a = p.xy - float2(0, .12); float d = box2(a, float2(.98, .72), .42); d = smin(d, tri2(p.xy, float2(-.64, -.36), float2(-.08, -.46), float2(-.72, -.94)) - .05, .08);
    ADD(seam(push(d, p.z, .25, .14), p.z, -.03), 10) ADD(push(d + .15, p.z - .24, .055, .045), 11) for (int i = -1; i < 2; i++) ADD(egg(p - float3(.42 * i, .12, .30), float3(.135, .135, .085)), 10)
""", ""),
    # A white envelope with a blue flap and a red button that closes it
    "mail": ("""
    float d = box2(p.xy, float2(1.0, .70), .20); ADD(push(d, p.z, .20, .11), 10) { float f = tri2(p.xy, float2(-.72, .50), float2(.72, .50), float2(0, -.06)) - .16; ADD(push(f, p.z - .20, .075, .06), 11) }
    ADD(disc(p - float3(0, -.04, .29), .175, .055, .04), 13)
""", ""),
    # A camera like a toy: white body, black grip, a large black lens with a blue ring
    "camera": ("""
    float3 q = p + float3(0, .08, 0); ADD(push(box2(q.xy - float2(.0, .62), float2(.34, .20), .12), q.z, .22, .09), 12) float d = box2(q.xy, float2(1.0, .66), .26); ADD(seam(push(d, q.z, .30, .13), q.z, -.02), 10)
    ADD(push(box2(q.xy - float2(-.80, -.04), float2(.13, .38), .11), q.z - .28, .08, .06), 12) ADD(cyl(q - float3(.64, .68, 0), .165, .085, .05), 13)
    { float3 l = q - float3(.10, -.04, .30); float r = length(l.xy); ADD(disc(l, .54, .12, .06), 12) ADD(max(disc(l - float3(0, 0, .13), .455, .09, .05), .30 - r), 11) ADD(max(disc(l - float3(0, 0, .12), .335, .08, .03), .25 - r), 10) ADD(egg(l - float3(0, 0, .10), float3(.27, .27, .13)), 16) ADD(egg(l - float3(-.09, .10, .205), float3(.055, .045, .02)), 10) }
    ADD(egg(q - float3(.79, .42, .30), float3(.095, .095, .05)), 14)
""", ""),
    # A white frame: a green hill, a blue sky, a yellow sun that stands out
    "photos": ("""
    float d = box2(p.xy, float2(.98, .84), .24); ADD(max(seam(push(d, p.z, .22, .12), p.z, -.02), -push(d + .17, p.z - .22, .14, .03)), 10) ADD(push(d + .16, p.z - .03, .06, .02), 11)
    { float in = d + .185; float h1 = max(length((p.xy - float2(-.34, -.86)) * float2(.92, 1)) - .78, in), h2 = max(length((p.xy - float2(.50, -.98)) * float2(.92, 1)) - .74, in); ADD(push(h1, p.z - .13, .07, .05), 15) ADD(push(h2, p.z - .18, .07, .05), 17) } ADD(egg(p - float3(.34, .28, .11), float3(.185, .185, .12)), 14)
""", ""),
    # A folded plate of a map with a road, a red pin on it
    "maps": ("""
    float3 q = p + float3(0, .34, 0); { float k = abs(fract((q.x + .99) / .99) - .5) * 2; float s = q.y - .13 * k; float d = box2(float2(q.x, s), float2(.99, .52), .12); float id = q.x < -.32 ? 10.0 : (q.x < .34 ? 11.0 : 10.0); ADD(push(d, q.z + .10 * k, .10, .06) * .80, id)
      float r = abs(s - .20 * sin(q.x * 3.2 + .4)) - .062; ADD(push(max(r, d + .07), q.z + .10 * k - .10, .030, .02) * .70, q.x < -.32 || q.x > .34 ? 14.0 : 10.0) }
    { float3 s = p - float3(.08, -.30, .20); ADD(pin(s, .050, .375, .82), 13) ADD(egg(s - float3(0, .82, .30), float3(.175, .175, .12)), 10) }
""", ""),
    # A calendar: white block, blue head, two black rings, one day in red
    "calendar": ("""
    float3 q = p + float3(0, .06, 0); float d = box2(q.xy, float2(.90, .86), .24); ADD(push(d, q.z, .24, .12), 10) ADD(max(push(d - .018, q.z - .01, .25, .12), .36 - q.y), 11) for (int i = -1; i < 2; i += 2) ADD(length(float3(q.x - .42 * i, max(abs(q.y - .82) - .13, 0.0), q.z - .16)) - .090, 12)
    { float2 g = q.xy - float2(0, -.24); float2 c = float2(clamp(round(g.x / .39), -1.0, 1.0) * .39, clamp(round((g.y - .175) / .35), -1.0, 0.0) * .35 + .175); ADD(push(box2(g - c, float2(.135, .120), .055), q.z - .245, .060, .045), c.x > .2 && c.y < 0 ? 13.0 : 18.0) }
""", ""),
    # An alarm clock with two blue bells
    "clock": ("""
    float3 q = p + float3(0, .10, 0); float r = length(q.xy); for (int i = -1; i < 2; i += 2) { ADD(rod(q, float3(.40 * i, -.62, 0), float3(.60 * i, -.90, .05), .100), 12) float3 s = q - float3(.50 * i, .74, 0); s = float3(rot(s.xy, .60 * i), s.z); ADD(max(egg(s, float3(.32, .27, .30)), -s.y - .04), 11) } ADD(rod(q, float3(-.17, 1.0, 0), float3(.17, 1.0, 0), .070), 12) ADD(rod(q, float3(0, .70, 0), float3(0, .98, 0), .050), 12)
    ADD(seam(disc(q, .80, .28, .14), q.z, -.02), 10) ADD(disc(q - float3(0, 0, .27), .60, .045, .03), 12) ADD(rod(q, float3(0, 0, .345), float3(0, .36, .345), .050), 10) ADD(rod(q, float3(0, 0, .345), float3(.25, .13, .345), .050), 10) ADD(egg(q - float3(0, 0, .36), float3(.095, .095, .06)), 13)
    for (int i = 0; i < 4; i++) { float a = i * 1.5708; ADD(egg(q - float3(sin(a) * .47, cos(a) * .47, .32), float3(.045, .045, .03)), 11) } (void) r;
""", ""),
    # Headphones: a white band, blue shells, black cushions
    "music": ("""
    float3 q = p + float3(0, .10, 0); { float2 a = float2(abs(q.x), q.y - .10); float t = a.y > 0 ? length(a) - .74 : a.x - .74; ADD(max(length(max(float2(abs(t) - .030, abs(q.z) - .09), 0.0)) - .060, -.30 - a.y), 10) ADD(max(length(max(float2(abs(t + .075) - .010, abs(q.z) - .07), 0.0)) - .045, .36 - a.y), 12) }
    for (int i = -1; i < 2; i += 2) { float3 s = q - float3(.74 * i, -.34, 0); s.x *= i; float r = length(s.yz * float2(.84, 1)); ADD(push(r - .36, s.x + .15, .13, .10), 12) ADD(push(r - .39, s.x - .10, .13, .09), 10) ADD(push(r - .27, s.x - .23, .07, .05), 11) }
""", ""),
    # A white cloud before a yellow sun, three blue drops
    "weather": ("""
    ADD(egg(p - float3(.42, .46, -.18), float3(.46, .46, .30)), 14) ADD(puffs((p - float3(-.04, .08, .08)) / 1.02) * 1.0, 10) for (int i = -1; i < 2; i++) ADD(pin(float3(p.x + .06 - .46 * i, p.y + .70 + (i ? 0.0 : .10), p.z - .08), .115, .025, .25), 11)
""", ""),
    # A thick gear, white, with a blue hub
    "settings": ("""
    float r = length(p.xy), a = atan2(p.y, p.x); float k = .5 + .5 * cos(a * 8); float d = r - .78 - .19 * smoothstep(.28, .72, k); ADD(seam(push(d, p.z, .24, .11), p.z, 0) * .66, 10) ADD(disc(p - float3(0, 0, .22), .54, .055, .04), 12) ADD(disc(p - float3(0, 0, .27), .41, .085, .07), 11) ADD(disc(p - float3(0, 0, .35), .155, .035, .025), 10)
""", ""),
    # A bag for the shop: white, blue below, a black handle
    "store": ("""
    float3 q = p + float3(0, .20, 0); { float b = box2(q.xy - float2(0, .70), float2(.36, .42), .34); for (int i = -1; i < 2; i += 2) ADD(max(length(float2(b, q.z - .15 * i)) - .068, .50 - q.y), 12) } float wide = .84 - .07 * q.y; float d = box2(q.xy, float2(wide, .74), .18); ADD(push(d, q.z, .34, .13) * .95, 10) ADD(max(push(d - .018, q.z, .358, .13) * .95, q.y + .10), 11)
    ADD(push(heart2((q.xy - float2(0, -.42)) / .46 + float2(0, .5)) * .46, q.z - .37, .055, .045), 10)
""", ""),
    # A blue heart with a white line of the pulse
    "health": ("""
    float d = heart2((p.xy + float2(0, .92)) / 1.62) * 1.62; ADD(push(d, p.z, .27, .20), 11)
    { float2 v[6] = { float2(-.62, .06), float2(-.30, .06), float2(-.13, .36), float2(.10, -.30), float2(.27, .06), float2(.62, .06) }; float l = 9; for (int i = 0; i < 5; i++) l = min(l, rod(p, float3(v[i], .285), float3(v[i + 1], .285), .062)); ADD(l, 10) }
""", ""),
    # A plate with a blue ring, a white fork and a black knife, thick as for children
    "food": ("""
    float3 q = p; float r = length(q.xy); ADD(disc(q, .62, .12, .09), 10) ADD(max(disc(q - float3(0, 0, .10), .50, .045, .03), .36 - r), 11) { float3 s = q - float3(-.84, 0, .10); ADD(rod(s, float3(0, -.72, 0), float3(0, .10, 0), .075), 12) ADD(push(box2(s.xy - float2(0, .28), float2(.165, .12), .09), s.z, .065, .05), 11) for (int i = -1; i < 2; i++) ADD(rod(s, float3(.115 * i, .30, 0), float3(.115 * i, .70, 0), .045), 11) }
    { float3 s = q - float3(.84, 0, .10); ADD(rod(s, float3(0, -.72, 0), float3(0, -.12, 0), .080), 12) float b = max(box2(s.xy - float2(0, .34), float2(.125, .42), .11), length(s.xy - float2(-.50, .06)) - .78); ADD(push(b, s.z, .060, .05), 11) }
""", ""),
    # A house: white walls, a blue roof, a black door, a yellow window
    "home": ("""
    ADD(push(box2(p.xy - float2(0, -.36), float2(.68, .54), .12), p.z, .44, .10), 10) ADD(box(p - float3(.46, .62, -.12), float3(.115, .28, .12), .05), 13) { float2 a = float2(abs(p.x), p.y - .84); float2 k = float2(.7649, -.6442); float t = clamp(dot(a, k), 0.0, 1.20); ADD(max(length(max(float2(length(a - k * t) - .06, abs(p.z) - .50), 0.0)) - .070, -9.0), 11) float f = tri2(p.xy, float2(-.62, .14), float2(.62, .14), float2(0, .70)); ADD(push(f, p.z, .43, .05), 10) }
    ADD(push(box2(p.xy - float2(-.22, -.54), float2(.19, .34), .10), p.z - .44, .055, .04), 12) ADD(egg(p - float3(-.11, -.55, .51), float3(.035, .035, .03)), 14) ADD(push(box2(p.xy - float2(.32, -.34), float2(.18, .18), .07), p.z - .44, .055, .04), 14)
""", ""),
    # A paw: a blue pad, four black toes, in white rims
    "pets": ("""
    { float d = smin(length((p.xy - float2(0, -.34)) * float2(.86, 1)) - .40, length((float2(abs(p.x), p.y) - float2(.30, -.56)) * float2(1, 1.05)) - .25, .16); ADD(push(d - .09, p.z, .20, .12), 10) ADD(push(d, p.z - .20, .085, .07), 11) }
    for (int i = 0; i < 4; i++) { float x = i < 2 ? -1.0 : 1.0; bool out_ = i == 0 || i == 3; float2 c = float2(x * (out_ ? .76 : .29), out_ ? .16 : .56); float2 s = rot(p.xy - c, -x * (out_ ? .40 : .10)); float d = length(s * float2(1.25, 1)) - .24; ADD(push(d * .85 - .065, p.z, .18, .10), 10) ADD(push(d * .85 + .01, p.z - .18, .080, .06), 12) }
""", ""),
}
