"""Blue Studio: thick models of glossy plastic, as toys for a studio: a white shell, a sky blue heart, black parts, now and then red, yellow or green.
A thing: (shape, look of its own ids from 40 on). Ids 10 to 18 are the same stuff in every thing."""

STUFF = """
static Look plastic(uint c, float3 n, float own) { Look m; m.col = lin(c); m.coat = 1; m.coatrough = .07; m.glow = lin(c) * own; float3 t = turned(n); m.glow += float3(.10, .11, .13) * smoothstep(.55, .95, t.y * .75 + t.z * .45); return m; }
static Look stuff(float id, float3 p, float3 n) { Look m; int k = int(id + .5);
    if (k == 10) { m = plastic(0xE9EEF6, n, .0); m.glow = float3(.075, .095, .135); }          // white shell, its shade a little blue
    else if (k == 11) m = plastic(0x1C9BFF, n, .16);                                             // sky blue
    else if (k == 12) { m.col = float3(.014, .015, .019); m.coat = 1; m.coatrough = .07; m.glow = float3(.006, .007, .010); m.coat *= mix(1.0, .22, smoothstep(.25, .85, n.y)); }  // black, black also where it looks up into the light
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
    # A clapperboard: white slate with a blue button to play
    "video": ("""
    { float d = box2(p.xy - float2(0, -.26), float2(.96, .62), .18); ADD(seam(push(d, p.z, .22, .11), p.z, 0), 10) ADD(disc(p - float3(0, -.26, .21), .43, .075, .055), 11) ADD(push(tri2(p.xy, float2(-.12, -.08), float2(-.12, -.44), float2(.20, -.26)) - .05, p.z - .29, .055, .04), 10) }
    { float2 q = rot(p.xy - float2(-.86, .44), .22); float k = floor((q.x + .4 * q.y) / .37); ADD(push(box2(q - float2(.88, .15), float2(.94, .165), .10), p.z, .20, .09), fmod(k + 8.0, 2.0) < .5 ? 12.0 : 10.0) } ADD(egg(p - float3(-.80, .44, .20), float3(.085, .085, .05)), 13)
""", ""),
    # A blue globe with white rings on a white foot
    "browser": ("""
    float3 q = p - float3(0, .16, 0); float3 s = float3(rot(q.xy, .36), q.z); ADD(length(q) - .72, 11) ADD(length(float2(length(s.xz) - .725, s.y)) - .040, 10) for (int i = -1; i < 2; i += 2) ADD(length(float2(length(s.xz) - .61, s.y - .39 * i)) - .036, 10) for (int i = 0; i < 3; i++) { float2 e = rot(s.xz, i * 1.0472 + .3); ADD(length(float2(length(float2(e.x, s.y)) - .725, e.y)) - .036, 10) }
    ADD(cyl(p + float3(0, .66, 0), .12, .13, .05), 12) ADD(cyl(p + float3(0, .86, 0), .52, .085, .07), 10)
""", ""),
    # A blue folder with white sheets
    "files": ("""
    ADD(push(min(box2(p.xy - float2(0, -.02), float2(.98, .70), .16), box2(p.xy - float2(-.50, .62), float2(.40, .22), .14)), p.z + .16, .10, .07), 17) ADD(box(float3(rot(p.xy - float2(.05, .16), -.04), p.z + .02), float3(.80, .62, .055), .05), 10) { float3 q = float3(p.x, p.y + .74, p.z - .16); q = float3(q.x, rot(q.yz, -.10)); ADD(push(box2(q.xy - float2(0, .54), float2(1.0, .55), .17), q.z, .13, .10), 11) ADD(push(box2(q.xy - float2(-.50, .74), float2(.27, .12), .08), q.z - .12, .045, .035), 10) }
""", ""),
    # A white pad with a blue head and a yellow pencil
    "notes": ("""
    float3 q = p + float3(.10, .04, 0); float d = box2(q.xy, float2(.76, .92), .18); ADD(push(d, q.z, .18, .10), 10) ADD(max(push(d - .014, q.z, .19, .10), .48 - q.y), 11) for (int i = 0; i < 4; i++) ADD(rod(q, float3(-.46, .26 - .27 * i, .18), float3(i == 3 ? .0 : .46, .26 - .27 * i, .18), .048), i ? 18.0 : 12.0) for (int i = -1; i < 2; i += 2) ADD(length(float3(q.x - .36 * i, max(abs(q.y - .88) - .10, 0.0), q.z - .13)) - .072, 12)
    { float3 s = float3(rot(p.xy - float2(.56, -.26), -.62), p.z - .32); ADD(cyl(s - float3(0, .16, 0), .135, .54, .05), 14) ADD(cyl(s - float3(0, .72, 0), .137, .06, .03), 10) ADD(cyl(s - float3(0, .85, 0), .130, .10, .08), 13) ADD(max(length(s.xz) - .135 * clamp((s.y + .76) / .38, .0, 1.0), max(s.y + .36, -.72 - s.y)) * .85, s.y < -.60 ? 12.0 : 10.0) }
""", ""),
    # A calculator, white, blue display, one red key
    "calculator": ("""
    float d = box2(p.xy, float2(.78, .98), .22); ADD(seam(push(d, p.z, .22, .11), p.z, 0), 10) ADD(push(box2(p.xy - float2(0, .58), float2(.58, .23), .10), p.z - .21, .055, .04), 11) { float2 g = p.xy - float2(0, -.30); float2 c = float2(clamp(round(g.x / .39), -1.0, 1.0) * .39, clamp(round(g.y / .35), -1.0, 1.0) * .35); ADD(push(box2(g - c, float2(.155, .135), .07), p.z - .23, .080, .06), c.x > .2 ? (c.y < -.2 ? 13.0 : 11.0) : 12.0) }
""", ""),
    # A game controller, white, black sticks, buttons in four colors
    "games": ("""
    float2 a = float2(abs(p.x), p.y); float d = smin(box2(p.xy - float2(0, .16), float2(.66, .38), .32), length((rot(a - float2(.70, -.14), .38)) * float2(1, .64)) - .33, .24); ADD(seam(push(d, p.z, .28, .19), p.z, 0), 10) { float3 s = p - float3(-.50, .20, .28); ADD(min(rod(s, float3(-.15, 0, 0), float3(.15, 0, 0), .070), rod(s, float3(0, -.15, 0), float3(0, .15, 0), .070)), 12) }
    { float2 s = p.xy - float2(.50, .20); float2 c = abs(s.x) > abs(s.y) ? float2(sign(s.x) * .155, 0) : float2(0, sign(s.y) * .155); ADD(egg(float3(s - c, p.z - .28), float3(.085, .085, .075)), abs(s.x) > abs(s.y) ? (s.x > 0 ? 13.0 : 11.0) : (s.y > 0 ? 14.0 : 15.0)) } for (int i = -1; i < 2; i += 2) { ADD(cyl(float3(p.x - .21 * i, p.z - .30, p.y + .13), .10, .06, .03), 12) ADD(egg(p - float3(.21 * i, -.13, .38), float3(.135, .135, .065)), 11) }
""", ""),
    # A blue address book, a white figure, colored tabs
    "contacts": ("""
    float d = box2(p.xy - float2(-.08, 0), float2(.78, .96), .18); ADD(push(d, p.z - .16, .070, .05), 11) ADD(push(d + .05, p.z, .12, .03), 10) ADD(push(d, p.z + .16, .070, .05), 11) ADD(rod(p, float3(-.74, -.82, 0), float3(-.74, .82, 0), .20), 11) for (int i = 0; i < 3; i++) ADD(push(box2(p.xy - float2(.74, .50 - .46 * i), float2(.18, .16), .07), p.z, .09, .06), i == 0 ? 13.0 : (i == 1 ? 14.0 : 15.0))
    { float3 s = p - float3(.05, 0, .24); ADD(egg(s - float3(0, .27, 0), float3(.23, .24, .13)), 10) float b = both(length((s.xy - float2(0, -.44)) * float2(.84, 1)) - .38, -s.y - .44, .10); ADD(push(b, s.z, .11, .08), 10) }
""", ""),
    # A blue wallet, a white card looks out
    "wallet": ("""
    ADD(push(box2(rot(p.xy - float2(-.06, .34), -.07), float2(.74, .36), .10), p.z + .10, .055, .04), 14) ADD(push(box2(rot(p.xy - float2(.08, .28), .05), float2(.74, .36), .10), p.z - .02, .055, .04), 10) float d = box2(p.xy - float2(0, -.16), float2(.98, .66), .22); ADD(push(d, p.z + .16, .12, .09), 17) ADD(max(push(d, p.z - .10, .17, .13), p.y - .34), 11) ADD(push(box2(p.xy - float2(.76, -.12), float2(.32, .20), .19), p.z - .27, .085, .06), 10) ADD(egg(p - float3(.65, -.12, .36), float3(.105, .105, .055)), 12)
""", ""),
    # A bank: white columns, a blue gable, a yellow coin
    "bank": ("""
    ADD(push(tri2(p.xy, float2(-.82, .40), float2(.82, .40), float2(0, .84)) - .12, p.z, .38, .09), 11) ADD(disc(p - float3(0, .57, .38), .175, .055, .035), 14) ADD(box(p - float3(0, .23, 0), float3(.88, .085, .36), .06), 10) { float x = clamp(round((p.x + .25) / .50), -1.0, 2.0) * .50 - .25; ADD(cyl(p - float3(x, -.24, .14), .145, .42, .05), 10) } ADD(box(p - float3(0, -.24, -.16), float3(.78, .44, .08), .04), 12) ADD(box(p + float3(0, .74, 0), float3(.94, .095, .40), .07), 10) ADD(box(p + float3(0, .92, 0), float3(1.04, .095, .48), .07), 11)
""", ""),
    # A shopping cart: a white basket, black wheels, blue, red and yellow goods
    "shopping": ("""
    ADD(box(p - float3(-.16, .34, 0), float3(.23, .34, .22), .08), 11) ADD(box(p - float3(.34, .28, .02), float3(.21, .26, .20), .08), 14) ADD(egg(p - float3(.10, .46, .20), float3(.20, .20, .19)), 13)
    { float k = clamp((p.y + .42) / .74, 0.0, 1.0); float wide = mix(.58, .86, k); float b = push(box2(float2(p.x - .06, p.y + .05), float2(wide, .38), .13), p.z, mix(.30, .40, k), .10) * .85; float in_ = push(box2(float2(p.x - .06, p.y - .10), float2(wide - .09, .44), .08), p.z, mix(.21, .31, k), .05) * .85; float slot = push(box2(float2(p.x - .06 - .30 * clamp(round((p.x - .06) / .30), -1.0, 1.0), p.y + .06), float2(.055, .17), .055), p.z - .40, .10, .02); ADD(max(max(b, -in_), -slot), 10) }
    ADD(rod(p, float3(-.66, .30, .0), float3(-.92, .62, 0), .085), 10) ADD(rod(p, float3(-.95, .64, -.30), float3(-.95, .64, .30), .105), 12) ADD(rod(p, float3(-.46, -.44, 0), float3(-.40, -.64, 0), .085), 10) ADD(rod(p, float3(-.42, -.64, 0), float3(.62, -.64, 0), .085), 10) for (int i = -1; i < 2; i += 2) for (int j = -1; j < 2; j += 2) { float3 s = p - float3(.08 + .46 * i, -.82, .24 * j); ADD(disc(s, .17, .075, .05), 12) ADD(egg(s - float3(0, 0, .07), float3(.075, .075, .04)), 11) }
""", ""),
    # An aeroplane like a toy: white body, blue wings, a red nose
    "flights": ("""
    float3 q = float3(rot(p.xy, -.62), p.z); float2 a = float2(abs(q.x), q.y); ADD(length(float3(q.x, max(abs(q.y - .02) - .52, 0.0) * .70, q.z)) - .27, 10) { float2 c = a - float2(0, .18); float w2 = max(max(c.y + .46 * c.x, -(c.y + .46 + .26 * c.x)), c.x - .88) - .04; ADD(push(w2 * .87, q.z + .05, .085, .07), 11) } { float2 c = a - float2(0, -.56); float w2 = max(max(c.y + .46 * c.x, -(c.y + .24 + .24 * c.x)), c.x - .38) - .04; ADD(push(w2 * .87, q.z, .070, .06), 11) } { float2 c = float2(q.y + .52, q.z); float w2 = max(max(c.x + .5 * c.y, -(c.x + .28 + .2 * c.y)), c.y - .46) - .03; ADD(max(push(w2 * .87, q.x, .065, .055), -c.y), 13) }
    ADD(max(egg(q - float3(0, .52, .05), float3(.25, .30, .255)), abs(q.y - .60) - .085), 12) for (int i = 0; i < 3; i++) ADD(egg(q - float3(0, .26 - .24 * i, .255), float3(.072, .072, .035)), 12) for (int i = -1; i < 2; i += 2) ADD(length(float3(q.x - .46 * i, max(abs(q.y - .06) - .11, 0.0), q.z + .05)) - .125, 17)
""", ""),
    # A small blue car with a white roof
    "car": ("""
    for (int i = -1; i < 2; i += 2) ADD(disc(float3(p.z - .02, p.y + .66, p.x - .66 * i), .27, .17, .08), 12) { float2 a = float2(abs(p.x), p.y); float cab = max(a.x * .94 + .30 * (p.y - .10) - .66, abs(p.y - .30) - .42) * .92; cab = smin(cab, -9.0, .001) * 0 + box2(float2(p.x, p.y - .32), float2(.66 - .20 * (p.y - .2), .42), .20); ADD(push(cab, p.z + .10, .40, .16) * .9, 10) ADD(push(cab + .13, p.z - .28, .055, .035) * .9, 12) }
    ADD(push(box2(p.xy - float2(0, -.26), float2(.98, .38), .28), p.z, .52, .20), 11) { float3 s = float3(abs(p.x) - .64, p.y + .18, p.z - .50); ADD(disc(s, .20, .07, .05), 10) ADD(egg(s - float3(0, 0, .07), float3(.125, .125, .05)), 14) } ADD(rod(p, float3(-.66, -.54, .50), float3(.66, -.54, .50), .095), 10) ADD(rod(p, float3(-.20, -.22, .52), float3(.20, -.22, .52), .055), 12)
""", ""),
    # The front of a fast train, white and blue
    "train": ("""
    float3 q = p - float3(0, .10, 0); float d = box2(q.xy, float2(.70, .80), .32); ADD(push(d, q.z, .46, .20), 10) ADD(max(push(d - .018, q.z, .475, .20), abs(q.y + .22) - .13), 11) ADD(push(box2(q.xy - float2(0, .26), float2(.52, .26), .16), q.z - .45, .055, .04), 12) ADD(push(box2(q.xy - float2(0, .66), float2(.20, .055), .05), q.z - .43, .055, .03), 14) for (int i = -1; i < 2; i += 2) ADD(egg(q - float3(.44 * i, -.54, .46), float3(.12, .12, .07)), 14)
    ADD(box(p + float3(0, .76, 0), float3(.50, .09, .42), .05), 12) for (int i = -1; i < 2; i += 2) ADD(box(p - float3(.56 * i, -.92, .10), float3(.075, .065, .72), .04), 12) for (int i = 0; i < 3; i++) ADD(box(p - float3(0, -.95, -.30 + .42 * i), float3(.86, .055, .085), .04), 18)
""", ""),
    # A blue suitcase on black wheels, a yellow label
    "travel": ("""
    float3 q = p + float3(0, .14, 0); { float b = box2(p.xy - float2(0, .66), float2(.32, .34), .12); ADD(max(length(float2(b, p.z + .06)) - .055, .40 - p.y), 12) } float d = box2(q.xy, float2(.68, .70), .20); float x = q.x - .27 * clamp(round(q.x / .27), -2.0, 2.0); ADD(push(d, q.z, .27, .13) + .030 * smoothstep(.055, .02, abs(abs(x) - .135)) * step(abs(q.x), .60), 11) ADD(max(push(d - .020, q.z, .285, .13), abs(q.y) - .075), 10) ADD(push(box2(q.xy - float2(0, 0), float2(.14, .11), .05), q.z - .29, .055, .04), 14)
    for (int i = -1; i < 2; i += 2) ADD(disc(p - float3(.46 * i, -.92, .06), .115, .09, .05), 12) ADD(rod(p, float3(-.16, .60, .10), float3(.16, .60, .10), .065), 10)
""", ""),
    # A dumbbell: blue plates, a white grip
    "fitness": ("""
    float3 q = float3(rot(p.xy, .55), p.z); q = float3(rot(q.xz, .35), q.y).xzy; ADD(length(float3(max(abs(q.x) - .40, 0.0), q.yz)) - .125, 10) float x = abs(q.x); ADD(push(length(q.yz) - .56, x - .52, .125, .08), 11) ADD(push(length(q.yz) - .42, x - .76, .115, .08), 12) ADD(push(length(q.yz) - .16, x - .92, .065, .04), 10)
""", ""),
    # A thick newspaper with a blue picture
    "news": ("""
    { float3 q = p - float3(.14, .06, -.16); ADD(push(box2(q.xy, float2(.82, .84), .12), q.z, .09, .06), 11) } float3 q = p - float3(-.08, -.04, .04); ADD(push(box2(q.xy, float2(.86, .90), .14), q.z, .13, .08), 10) ADD(push(box2(q.xy - float2(0, .62), float2(.66, .12), .07), q.z - .13, .050, .04), 12) ADD(push(box2(q.xy - float2(-.32, .10), float2(.34, .28), .09), q.z - .13, .055, .04), 11) ADD(egg(q - float3(-.20, .22, .18), float3(.085, .085, .035)), 14)
    for (int i = 0; i < 3; i++) ADD(rod(q, float3(.22, .32 - .21 * i, .135), float3(.60, .32 - .21 * i, .135), .046), 18) for (int i = 0; i < 2; i++) ADD(rod(q, float3(-.60, -.42 - .21 * i, .135), float3(i ? .20 : .60, -.42 - .21 * i, .135), .046), 18)
""", ""),
    # Three books that stand: blue, white, red
    "books": ("""
    for (int i = 0; i < 3; i++) { float3 q = p - float3(i == 0 ? -.56 : (i == 1 ? -.10 : .46), i == 2 ? -.06 : (i == 0 ? .02 : -.08), 0); if (i == 2) q = float3(rot(q.xy, .24), q.z); float tall = i == 0 ? .86 : .76; float id = i == 0 ? 11.0 : (i == 1 ? 10.0 : 13.0); ADD(box(q, float3(.205, tall, .46), .085), id) ADD(max(box(q, float3(.220, tall + .012, .475), .085), abs(abs(q.y) - tall * .66) - .055), i == 1 ? 11.0 : 10.0) } ADD(box(p + float3(0, .95, 0), float3(1.02, .075, .56), .06), 12)
""", ""),
    # A recorder: white, a blue display with bars, a red button
    "recorder": ("""
    float d = box2(p.xy, float2(.54, 1.0), .22); ADD(seam(push(d, p.z, .23, .12), p.z, 0), 10) ADD(push(box2(p.xy - float2(0, .42), float2(.38, .36), .12), p.z - .22, .055, .04), 12) for (int i = -2; i < 3; i++) { float tall = i == 0 ? .20 : (abs(i) == 1 ? .12 : .05); ADD(rod(p, float3(.135 * i, .42 - tall, .285), float3(.135 * i, .42 + tall, .285), .040), 11) } ADD(disc(p - float3(0, -.38, .22), .31, .055, .04), 18) ADD(egg(p - float3(0, -.38, .28), float3(.225, .225, .10)), 13) for (int i = -1; i < 2; i += 2) ADD(egg(p - float3(.26 * i, -.82, .23), float3(.075, .075, .04)), 11)
""", ""),
    # A studio microphone on its foot: white cage, blue band
    "podcasts": ("""
    float3 q = p - float3(0, .30, 0); float cap_ = length(float3(q.x, q.y - clamp(q.y, -.26, .26), q.z)) - .37; float groove = .030 * smoothstep(.55, .95, abs(sin(q.y * 17))) * step(.09, q.y); ADD((cap_ + groove) * .8, 10) ADD(max(cap_ - .025, abs(q.y + .02) - .085), 11) ADD(max(cap_ - .004, q.y + .10), 12) { float2 a = float2(abs(q.x), q.y + .10); float t = a.y > 0 ? abs(a.x - .54) : abs(length(a) - .54); ADD(max(length(float2(t, q.z)) - .070, a.y - .22), 10) } for (int i = -1; i < 2; i += 2) ADD(egg(q - float3(.54 * i, .14, 0), float3(.11, .11, .11)), 13)
    ADD(rod(p, float3(0, -.36, 0), float3(0, -.86, 0), .080), 10) ADD(cyl(p + float3(0, .92, 0), .48, .080, .06), 11)
""", ""),
    # A radio: white, a black speaker, a blue dial, a red antenna tip
    "radio": ("""
    float3 q = p + float3(0, .18, 0); float d = box2(q.xy, float2(1.0, .64), .24); ADD(rod(p, float3(.60, .42, -.06), float3(.22, .98, -.06), .055), 12) ADD(egg(p - float3(.21, 1.0, -.06), float3(.105, .105, .105)), 13) ADD(seam(push(d, q.z, .30, .15), q.z, 0), 10) { float3 s = q - float3(-.42, -.02, .29); ADD(disc(s, .44, .055, .04), 11) ADD(disc(s - float3(0, 0, .055), .33, .045, .03), 12) for (int i = 0; i < 7; i++) { float a = i * 1.0472; float2 c = i == 6 ? float2(0) : .18 * float2(cos(a), sin(a)); ADD(egg(s - float3(c, .10), float3(.050, .050, .025)), 10) } }
    ADD(push(box2(q.xy - float2(.48, .22), float2(.33, .15), .08), q.z - .29, .055, .04), 11) ADD(rod(q, float3(.58, .13, .355), float3(.58, .31, .355), .030), 13) for (int i = 0; i < 2; i++) ADD(disc(q - float3(.31 + .35 * i, -.24, .30), .125, .080, .05), i ? 14.0 : 12.0)
""", ""),
    # A television with two antennas, a blue screen
    "tv": ("""
    float3 q = p + float3(0, .16, 0); float d = box2(q.xy, float2(1.0, .70), .28); for (int i = -1; i < 2; i += 2) { ADD(rod(q, float3(.44 * i, -.64, 0), float3(.56 * i, -.86, .05), .095), 12) ADD(rod(q, float3(0, .64, 0), float3(.36 * i, 1.08, 0), .050), 12) ADD(egg(q - float3(.37 * i, 1.10, 0), float3(.105, .105, .105)), 13) } ADD(seam(push(d, q.z, .30, .16), q.z, 0), 10) ADD(push(box2(q.xy - float2(-.18, 0), float2(.66, .50), .22), q.z - .29, .050, .035), 12) ADD(push(box2(q.xy - float2(-.18, 0), float2(.57, .41), .18), q.z - .32, .060, .05), 11)
    for (int i = 0; i < 2; i++) ADD(disc(q - float3(.73, .24 - .38 * i, .29), .125, .070, .05), i ? 14.0 : 11.0) ADD(push(tri2(q.xy, float2(-.28, .15), float2(-.28, -.15), float2(-.02, 0)) - .06, q.z - .385, .050, .04), 10)
""", ""),
    # Two speech bubbles, a letter on each
    "translate": ("""
    { float2 a = p.xy - float2(-.34, .34); float d = box2(a, float2(.62, .54), .24); d = smin(d, tri2(p.xy, float2(-.74, -.08), float2(-.36, -.14), float2(-.76, -.46)) - .04, .06); ADD(push(d, p.z + .10, .17, .10), 10)
      float3 s = p - float3(-.36, .34, .10); ADD(min(min(rod(s, float3(-.24, -.28, 0), float3(0, .30, 0), .068), rod(s, float3(.24, -.28, 0), float3(0, .30, 0), .068)), rod(s, float3(-.14, -.09, 0), float3(.14, -.09, 0), .058)), 12) }
    { float2 a = p.xy - float2(.38, -.32); float d = box2(a, float2(.60, .54), .24); d = smin(d, tri2(p.xy, float2(.36, -.78), float2(.74, -.74), float2(.80, -1.0)) - .04, .06); ADD(push(d, p.z - .20, .17, .10), 11)
      float3 s = p - float3(.38, -.33, .39); float l = min(min(rod(s, float3(-.03, .37, 0), float3(.04, .29, 0), .052), rod(s, float3(-.35, .16, 0), float3(.35, .16, 0), .052)), min(min(rod(s, float3(.18, .16, 0), float3(.02, -.13, 0), .052), rod(s, float3(.02, -.13, 0), float3(-.33, -.34, 0), .052)), min(rod(s, float3(-.18, .16, 0), float3(-.02, -.13, 0), .052), rod(s, float3(-.02, -.13, 0), float3(.33, -.34, 0), .052)))); ADD(l, 10) }
""", ""),
    # A blue backpack with a white pocket
    "school": ("""
    float3 q = p + float3(0, .06, 0); { float b = box2(q.xy - float2(0, .86), float2(.24, .20), .18); ADD(max(length(float2(b, q.z)) - .075, .70 - q.y), 12) } for (int i = -1; i < 2; i += 2) ADD(push(box2(q.xy - float2(.78 * i, -.38), float2(.20, .34), .15), q.z + .02, .24, .12), 17) float d = box2(q.xy, float2(.76, .90), .40); ADD(push(d, q.z, .38, .20), 11) ADD(max(push(d - .022, q.z - .01, .39, .20), .14 - q.y + .10 * q.x * q.x), 10) ADD(push(box2(q.xy - float2(0, -.48), float2(.52, .33), .15), q.z - .38, .10, .08), 10) ADD(rod(q, float3(-.32, -.32, .485), float3(.32, -.32, .485), .035), 12) ADD(egg(q - float3(0, .12, .41), float3(.12, .14, .07)), 13)
""", ""),
    # A palette with four colors, a blue brush
    "drawing": ("""
    float2 a = p.xy - float2(-.06, 0); float d = length(a * float2(.92, 1.08)) - .90; d = max(d, .17 - length(a - float2(.36, -.40))); ADD(push(d, p.z, .15, .09), 10) float2 v[5] = { float2(-.58, -.08), float2(-.40, .40), float2(.06, .54), float2(.50, .32), float2(-.34, -.48) }; for (int i = 0; i < 5; i++) ADD(egg(p - float3(v[i] + float2(-.06, 0), .15), float3(.175, .165, .095)), i == 0 ? 13.0 : (i == 1 ? 11.0 : (i == 2 ? 14.0 : (i == 3 ? 15.0 : 12.0))))
    { float3 q = float3(rot(p.xy - float2(.36, .02), -.72), p.z - .34); ADD(length(float3(q.x, q.y - clamp(q.y, -.10, .92), q.z)) - .080, 11) ADD(cyl(q + float3(0, .20, 0), .108, .11, .03), 10) ADD(egg(q + float3(0, .46, 0), float3(.130, .24, .11)), 12) }
""", ""),
    # A cooking pot, white, a blue lid
    "recipes": ("""
    float3 q = p + float3(0, .16, 0); for (int i = -1; i < 2; i += 2) ADD(length(float2(length((q.xy - float2(.80 * i, .10)) * float2(1, 1.2)) - .17, q.z)) - .070, 12) ADD(cyl(q + float3(0, .14, 0), .78, .48, .16), 10) ADD(max(cyl(q + float3(0, .14, 0), .800, .50, .16), abs(q.y + .32) - .080), 11) ADD(cyl(q - float3(0, .38, 0), .84, .070, .06), 11) ADD(max(egg(q - float3(0, .40, 0), float3(.76, .32, .76)), .38 - q.y), 11) ADD(cyl(q - float3(0, .74, 0), .075, .07, .03), 12) ADD(egg(q - float3(0, .86, 0), float3(.17, .13, .17)), 13)
""", ""),
    # A cup to take away: white, a blue sleeve, a black lid
    "coffee": ("""
    float3 q = p + float3(0, .06, 0); float k = clamp((q.y + .86) / 1.5, 0.0, 1.0); float r = length(q.xz), R = mix(.42, .60, k); ADD((max(r - R, abs(q.y + .11) - .75) - .04) * .9, 10) ADD((max(r - R - .035, abs(q.y + .16) - .30) - .035) * .9, 11) ADD(cyl(q - float3(0, .68, 0), .68, .075, .05), 12) ADD(cyl(q - float3(0, .82, 0), .58, .095, .07), 12) ADD(push(heart2((q.xy - float2(0, -.38)) / .42 + float2(0, 0)) * .42, q.z - .56, .080, .05), 10)
""", ""),
    # A blue ticket with a white star, a yellow one behind it
    "tickets": ("""
    for (int i = 0; i < 2; i++) { float2 s = rot(p.xy - (i ? float2(-.02, -.12) : float2(.05, .24)), i ? .12 : -.18); float d = box2(s, float2(.98, .50), .13); d = -smin(-d, length(float2(abs(s.x) - 1.0, s.y)) - .17, .05); ADD(push(d, p.z - (i ? .16 : -.10), .11, .07), i ? 11.0 : 14.0) if (i) { ADD(push(star2(s - float2(-.20, 0), .28, .5) - .045, p.z - .27, .055, .04), 10) for (int j = -1; j < 2; j++) ADD(egg(float3(s - float2(.48, .24 * j), p.z - .27), float3(.050, .075, .03)), 10) } }
""", ""),
    # A torch, blue, a black ring, a yellow light
    "flashlight": ("""
    float3 q = float3(rot(p.xy, -.70), p.z); float y = q.y; ADD(cyl(q + float3(0, .42, 0), .255, .50, .09), 11) for (int i = 0; i < 3; i++) ADD(cyl(q + float3(0, .62 + .13 * i, 0), .275, .035, .03), 12) { float k = clamp((y - .02) / .40, 0.0, 1.0); ADD((max(length(q.xz) - mix(.26, .44, k * k * (3 - 2 * k)), max(-.02 - y, y - .56)) - .04) * .7, 10) ADD(cyl(q - float3(0, .60, 0), .500, .085, .06), 12) ADD(egg(q - float3(0, .65, 0), float3(.40, .15, .40)), 14) } ADD(push(box2(q.xy + float2(0, .20), float2(.085, .14), .08), q.z - .26, .055, .04), 13)
    { float3 s = q - float3(0, .32, 0); for (int i = -1; i < 2; i++) { float2 v = rot(s.xy, i * .52); ADD(rod(float3(v, s.z), float3(0, .72, 0), float3(0, .88, 0), .070), 14) } }
""", ""),
    # A compass: a white case, a black face, a red and white needle
    "compass": ("""
    float3 q = p + float3(0, .10, 0); float r = length(q.xy); ADD(hoop(p - float3(0, .90, 0), .14, .070), 12) ADD(seam(push(r - .86, q.z, .24, .13), q.z, 0), 10) ADD(push(r - .69, q.z - .22, .055, .04), 11) for (int i = 0; i < 4; i++) { float a = i * 1.5708; ADD(egg(q - float3(sin(a) * .54, cos(a) * .54, .275), float3(.062, .062, .035)), 10) } { float2 c = rot(q.xy, .60); float w2 = (abs(c.x) - .18 * (1 - abs(c.y) / .52)) * .93; ADD(max(push(w2, q.z - .32, .055, .03), abs(c.y) - .52), c.y > 0 ? 13.0 : 10.0) } ADD(egg(q - float3(0, 0, .39), float3(.095, .095, .05)), 12)
""", ""),
    # A sheet between four blue corners, a red line runs over it
    "scanner": ("""
    ADD(push(box2(p.xy, float2(.56, .72), .12), p.z, .13, .08), 10) for (int i = 0; i < 4; i++) if (i != 2) ADD(rod(p, float3(-.32, .44 - .27 * i, .135), float3(i == 3 ? .04 : .32, .44 - .27 * i, .135), .048), 12) { float2 a = abs(p.xy); float l = min(length(float2(a.x - clamp(a.x, .60, .80), a.y - .96)), length(float2(a.x - .88, a.y - clamp(a.y, .62, .88)))); float c = abs(length(max(a - float2(.80, .88), 0.0)) - .08); if (a.x > .80 && a.y > .88) l = min(l, c); ADD(length(float2(l, p.z)) - .098, 11) } ADD(rod(p, float3(-.92, -.09, .24), float3(.92, -.09, .24), .078), 13)
""", ""),
    # A padlock: a blue body, a white shackle
    "passwords": ("""
    float3 q = p + float3(0, .30, 0); { float2 a = float2(abs(q.x), q.y - .42); float t = a.y > .30 ? abs(length(float2(a.x, a.y - .30)) - .43) : abs(a.x - .43); ADD(max(length(float2(t, q.z)) - .130, .30 - q.y), 10) } ADD(seam(push(box2(q.xy, float2(.80, .62), .24), q.z, .34, .17), q.z, 0), 11) ADD(disc(q - float3(0, 0, .33), .33, .055, .04), 10) ADD(egg(q - float3(0, .07, .38), float3(.115, .115, .05)), 12) ADD(rod(q, float3(0, .02, .385), float3(0, -.16, .385), .055), 12)
""", ""),
    # A white shield, a blue one on it, with a tick
    "security": ("""
    float d = shield(p.xy - float2(0, .06), 1.10); ADD(push(d, p.z, .22, .13), 10) ADD(push(d + .15, p.z - .20, .10, .07), 11) { float3 s = p - float3(0, -.02, .32); ADD(min(rod(s, float3(-.30, .02, 0), float3(-.08, -.22, 0), .095), rod(s, float3(-.08, -.22, 0), float3(.33, .27, 0), .095)), 10) }
""", ""),
    # A friendly robot, white, with a black face and blue eyes
    "assistant": ("""
    float3 q = p - float3(0, .08, 0); ADD(box(q, float3(.82, .64, .52), .32), 10) ADD(push(box2(q.xy - float2(0, -.02), float2(.62, .42), .26), q.z - .50, .075, .06), 12) ADD(egg(float3(abs(q.x) - .26, q.y - .05, q.z - .57), float3(.105, .140, .045)), 11) { float t = clamp(atan2(q.x, -(q.y - .0)), -.60, .60); ADD(length(float3(q.xy - float2(sin(t), -cos(t)) * .26, q.z - .58)) - .040, 11) } ADD(push(length(q.yz) - .24, abs(q.x) - .86, .095, .07), 11) ADD(rod(q, float3(0, .60, 0), float3(0, .86, 0), .055), 12) ADD(egg(q - float3(0, .94, 0), float3(.145, .145, .145)), 13) ADD(box(p + float3(0, .84, 0), float3(.52, .15, .34), .13), 11)
""", ""),
    # A magnifying glass: a white ring, a blue lens, a black grip
    "search": ("""
    float3 q = p - float3(-.20, .22, 0); float r = length(q.xy); ADD(egg(q, float3(.58, .58, .17)), 11) ADD(length(float2(r - .60, q.z)) - .145, 10) ADD(egg(q - float3(-.24, .24, .145), float3(.13, .10, .04)), 10) { float3 s = float3(rot(q.xy, .785), q.z); s.y = -s.y; ADD(length(float3(s.x, s.y - clamp(s.y, .94, 1.30), s.z)) - .175, 12) ADD(length(float3(s.x, s.y - clamp(s.y, .72, .86), s.z)) - .125, 10) ADD(max(length(s.xz) - .190, abs(s.y - .96) - .055), 13) }
""", ""),
    # A blue arrow goes down into a white tray
    "downloads": ("""
    { float d = smin(box2(p.xy - float2(0, .48), float2(.20, .42), .09), tri2(p.xy, float2(-.38, .16), float2(.38, .16), float2(0, -.24)) - .09, .04); ADD(push(d, p.z, .20, .11), 11) } { float d = max(box2(p.xy - float2(0, -.58), float2(.96, .40), .20), -box2(p.xy - float2(0, -.18), float2(.62, .50), .16)); ADD(push(d, p.z, .34, .10), 10) } ADD(egg(p - float3(.72, -.74, .34), float3(.085, .085, .045)), 15) ADD(rod(p, float3(-.46, -.82, .33), float3(.18, -.82, .33), .048), 12)
""", ""),
    # A white cloud with a blue arrow that rises
    "cloud": ("""
    ADD(puffs((p - float3(0, .02, 0)) / 1.08) * 1.02, 10) { float3 s = p - float3(-.10, -.04, .54); ADD(disc(s, .37, .075, .05), 11) s.z -= .09; ADD(min(min(rod(s, float3(0, -.19, 0), float3(0, .19, 0), .066), rod(s, float3(0, .19, 0), float3(-.15, .04, 0), .066)), rod(s, float3(0, .19, 0), float3(.15, .04, 0), .066)), 10) }
""", ""),
    # Two figures: one white, one blue
    "people": ("""
    { float3 q = p - float3(.40, .12, -.24); ADD(egg(q - float3(0, .40, 0), float3(.29, .29, .28)), 10) float b = egg(q - float3(0, -.42, 0), float3(.45, .52, .34)); ADD(-smin(-b, q.y + .72, .08), 10) } { float3 q = p - float3(-.28, -.04, .20); ADD(egg(q - float3(0, .42, 0), float3(.34, .34, .32)), 11) float b = egg(q - float3(0, -.46, 0), float3(.56, .56, .42)); ADD(-smin(-b, q.y + .80, .08), 11) }
""", ""),
    # A green plant in a white pot with a blue band
    "plants": ("""
    { float3 q = p + float3(0, .60, 0); float k = clamp((q.y + .36) / .72, 0.0, 1.0); float r = length(q.xz) - mix(.36, .50, k); ADD((max(r, abs(q.y) - .34) - .05) * .9, 10) ADD((max(r - .012, abs(q.y - .02) - .10) - .05) * .9, 11) ADD(cyl(q - float3(0, .30, 0), .46, .06, .02), 12) } { float3 q = p + float3(0, .22, 0); for (int i = 0; i < 5; i++) { float t = i == 0 ? 0.0 : (i < 3 ? (i == 1 ? .58 : -.58) : (i == 3 ? 1.12 : -1.12)); float L = i == 0 ? 1.12 : (i < 3 ? .98 : .74); float3 s = float3(rot(q.xy, t), q.z - (i == 0 ? -.04 : (i < 3 ? .05 : .14))); ADD(egg(s - float3(0, L * .54, 0), float3(.165, L * .52, .105)) * .85, 15) } }
""", ""),
    # A white moon and two yellow stars, on black: a night lamp
    "sleep": ("""
    float2 q = p.xy - float2(-.08, 0); float d = -smin(-(length(q) - .94), length(q - float2(.50, .28)) - .74, .10); ADD(seam(push(d, p.z, .26, .15), p.z, 0), 11) for (int i = 0; i < 3; i++) { float2 c = i == 0 ? float2(-.62, .22) : (i == 1 ? float2(-.52, -.32) : float2(-.10, -.68)); ADD(disc(p - float3(c + float2(-.08, 0), .25), i == 0 ? .10 : (i == 1 ? .13 : .085), .035, .025), 17) } ADD(push(star2(p.xy - float2(.46, .34), .27, .5) - .07, p.z, .14, .08), 14) ADD(push(star2(p.xy - float2(.80, -.12), .14, .5) - .05, p.z, .10, .06), 10)
""", ""),
    # Three smooth stones, one on the other, a green leaf
    "calm": ("""
    ADD(egg(p + float3(0, .56, 0), float3(.94, .30, .62)), 12) ADD(egg(p + float3(-.04, .10, 0), float3(.72, .25, .50)), 11) ADD(egg(p - float3(.02, .28, 0), float3(.50, .20, .38)), 10) { float3 s = p - float3(.02, .44, .02); ADD(leaf(s, -.55, .26, .12) * .85, 15) ADD(leaf(s - float3(0, 0, .02), .62, .22, .10) * .85, 15) }
""", ""),
    # A basketball in sky blue with black seams
    "sports": ("""
    float3 q = float3(rot(p.xy, .32), p.z); q = float3(rot(q.xz, .42), q.y).xzy; float l = min(min(abs(q.x), abs(q.y)), abs(length(q.xy * float2(1, 1) - float2(sign(q.x) * 1.16, 0)) - .74)); ADD(length(p) - .94 + .030 * smoothstep(.040, .020, l), l < .030 ? 12.0 : 11.0)
""", ""),
    # A white briefcase with a blue lid
    "work": ("""
    float3 q = p + float3(0, .16, 0); { float b = box2(q.xy - float2(0, .72), float2(.34, .24), .16); ADD(max(length(float2(b, q.z)) - .095, .58 - q.y), 12) } float d = box2(q.xy, float2(1.0, .68), .22); ADD(push(d, q.z, .34, .15), 10) ADD(max(push(d - .020, q.z, .355, .15), .02 - q.y + .12 * q.x * q.x), 11) for (int i = -1; i < 2; i += 2) ADD(push(box2(q.xy - float2(.50 * i, .06), float2(.115, .165), .06), q.z - .36, .060, .045), 12)
""", ""),
    # A white box with a blue ribbon
    "gifts": ("""
    ADD(box(p - float3(0, -.42, 0), float3(.74, .50, .58), .10), 10) ADD(box(p - float3(0, .12, 0), float3(.86, .17, .68), .09), 10) ADD(box(p - float3(0, -.42, 0), float3(.17, .515, .600), .06), 11) ADD(box(p - float3(0, -.42, 0), float3(.755, .515, .16), .06), 11) ADD(box(p - float3(0, .12, 0), float3(.18, .186, .700), .06), 11) ADD(box(p - float3(0, .12, 0), float3(.880, .186, .17), .06), 11)
    { float3 q = float3(abs(p.x), p.y - .34, p.z); float2 v = rot(q.xy - float2(.34, .22), .95); float l = length(v * float2(1.6, 1)) - .30; ADD(length(float2(l, q.z)) * .75 - .092, 11) } ADD(egg(p - float3(0, .42, .02), float3(.17, .15, .17)), 13)
""", ""),
    # A clipboard: blue board, white sheet, ticks
    "tasks": ("""
    float3 q = p + float3(0, .06, 0); ADD(push(box2(q.xy, float2(.80, .94), .18), q.z, .15, .09), 11) ADD(push(box2(q.xy - float2(0, -.06), float2(.65, .77), .10), q.z - .14, .055, .04), 10) ADD(push(box2(q.xy - float2(0, .86), float2(.36, .15), .10), q.z - .15, .12, .08), 12) ADD(hoop(q - float3(0, 1.0, .12), .10, .060), 12)
    for (int i = 0; i < 3; i++) { float y = .40 - .41 * i; ADD(push(box2(q.xy - float2(-.36, y), float2(.14, .14), .06), q.z - .195, .045, .035), i < 2 ? 15.0 : 18.0) if (i < 2) { float3 s = q - float3(-.36, y, .245); ADD(min(rod(s, float3(-.065, 0, 0), float3(-.015, -.050, 0), .028), rod(s, float3(-.015, -.050, 0), float3(.070, .055, 0), .028)), 10) } ADD(rod(q, float3(-.06, y, .195), float3(.44, y, .195), .050), 18) }
""", ""),
    # A white video camera beside two speech dots: a call with others on a screen
    "meetings": ("""
    float3 q = p - float3(0, .10, 0); ADD(push(box2(q.xy, float2(1.0, .72), .18), q.z, .15, .09), 10) ADD(push(box2(q.xy, float2(.86, .58), .11), q.z - .14, .045, .03), 12) for (int i = 0; i < 2; i++) { float x = i ? .43 : -.43; ADD(push(box2(q.xy - float2(x, 0), float2(.38, .50), .08), q.z - .175, .035, .025), i ? 14.0 : 11.0) ADD(egg(q - float3(x, .16, .22), float3(.155, .160, .085)), 10) float b = both(length((q.xy - float2(x, -.40)) * float2(.88, 1)) - .28, -q.y - .43, .06); ADD(push(b, q.z - .22, .070, .05), 10) } ADD(box(p + float3(0, .74, 0), float3(.12, .14, .09), .04), 12) ADD(cyl(p + float3(0, .92, 0), .46, .070, .05), 11)
""", ""),
}
