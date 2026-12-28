"""Night glass: blown bodies one can see through, in deep blue, violet and teal, and one small warm lamp in each thing.
The bodies are hollow. The tracer bends the light in their walls, so what stands behind shows through them, and the wallpaper too.
A thing: (shape, where its lamp is, how far the lamp reaches, {id: (kind, color)}). Kinds: glass (its color is what gets through both walls), lamp, ice, ink."""
HEAD = """
#define WALL .055
static float blown(float d, float t = WALL) { return max(d, -(d + t)); }
static Look clear_(uint c, float3 p, float3 n, float3 lamp, float reach, uint warm) { Look m; m.glass = 1; float3 k = lin(c); m.tint = pow(max(k, float3(.05, .03, .004)), float3(1 / (2.6 * WALL))); m.col = .5;
    float e = pow(1 - clamp(n.z, 0.0, 1.0), 2.2); float3 l = p - lamp; float near = exp(-dot(l, l) / (reach * reach));
    float3 h = normalize(float3(-.42, .66, .62)); float s = smoothstep(.90, 1.0, dot(n, h));
    m.glow = k * (.05 + 1.25 * e) + lin(warm) * near * (.13 + .75 * e) + float3(.80, .88, 1.0) * .42 * s; return m; }
static Look bulb(uint c, float3 n) { Look m; m.col = 0; float z = clamp(dot(n, normalize(float3(-.25, .35, .9))), 0.0, 1.0); m.glow = lin(c) * (.70 + 1.7 * z * z) + float3(1.0, .85, .55) * 1.3 * pow(z, 5.0); return m; }
static Look frost(uint c) { Look m; m.col = lin(c); m.rough = .9; m.glow = lin(c) * .42; return m; }
static Look ink(uint c) { Look m; m.col = lin(c); m.coat = .4; m.coatrough = .3; return m; }
"""
WARM = 0xFFB040
BLUE, VIOLET, TEAL, ICE = 0x2C50E6, 0x7436EA, 0x109CB0, 0xE4ECFF
GLASS = {
    "Messages": ("""
    { float3 q = p - float3(.24, .30, -.32); float d = box2(q.xy, float2(.74, .50), .30); d = smin(d, tri2(q.xy, float2(.30, -.35), float2(.62, -.35), float2(.66, -.70)) - .05, .10); ADD(blown(push(d, q.z, .20, .16)), 11) }
    { float3 q = p - float3(-.20, -.16, .20); float d = box2(q.xy, float2(.80, .54), .32); d = smin(d, tri2(q.xy, float2(-.58, -.38), float2(-.18, -.38), float2(-.60, -.80)) - .05, .10); ADD(blown(push(d, q.z, .24, .19)), 10)
      ADD(egg(float3(abs(q.x + .21) - .21, q.y, q.z - .24), float3(.125, .125, .09)), 12) ADD(egg(float3(q.x - .42, q.y, q.z - .23), float3(.15, .15, .12)), 13) }
""", (.22, -.16, .20), .52, {10: ("glass", BLUE), 11: ("glass", TEAL), 12: ("ice", ICE), 13: ("lamp", WARM)}),
    "Camera": ("""
    { float body = push(box2(p.xy + float2(0, .10), float2(1.0, .66), .26), p.z, .32, .19), top = push(box2(p.xy - float2(0, .58), float2(.40, .22), .14), p.z, .24, .13); ADD(blown(smin(body, top, .16)), 10) }
    ADD(push(box2(p.xy - float2(-.70, .64), float2(.17, .10), .07), p.z, .15, .08), 15)
    { float3 q = p - float3(0, -.12, .42); ADD(hoop(q, .47, .105), 11) ADD(egg(q + float3(0, 0, .10), float3(.31, .31, .20)), 13) }
    ADD(egg(p - float3(.74, .30, .33), float3(.10, .10, .06)), 12)
""", (0, -.12, .32), .62, {10: ("glass", BLUE), 11: ("glass", VIOLET), 12: ("ice", ICE), 13: ("lamp", WARM), 15: ("ice", 0x5C9CFF)}),
    "Weather": ("""
    { float3 q = p - float3(.34, .34, -.26); ADD(length(q) - .40, 13) float a = atan2(q.y, q.x), k = 6.28319 / 9; float w = round(a / k); a = a - k * w; float r = length(q.xy); float3 c = float3(r * cos(a), r * sin(a), q.z); if (w > -1.5 && w < 4.5) ADD(rod(c, float3(.60, 0, 0), float3(.73, 0, 0), .085), 14) else ADD(length(c - float3(.28, 0, 0)) - .05, 13) }
    { float3 q = p - float3(-.12, -.34, .24); float z = q.z * 1.15; float d = length(float3(q.x + .52, q.y + .06, z)) - .36; d = smin(d, length(float3(q.x + .04, q.y - .20, z)) - .50, .10); d = smin(d, length(float3(q.x - .54, q.y + .03, z)) - .40, .10);
      d = smin(d, box(float3(q.x, q.y + .22, z), float3(.86, .20, .30), .19), .08); ADD(blown(d) * .87, 10) }
""", (.34, .34, -.1), .62, {10: ("glass", BLUE), 13: ("lamp", WARM), 14: ("lamp", 0xFF8A30)}),
    "Clock": ("""
    float3 q = p - float3(0, -.08, 0);
    float body = disc(q, .86, .27, .20); ADD(blown(body), 10) ADD(disc(q - float3(0, 0, .25), .53, .07, .05), 13)
    { float3 b = float3(abs(q.x), q.y, q.z); ADD(max(blown(egg(b - float3(.58, .74, -.02), float3(.35, .35, .30))), .012 - body), 11)
      ADD(rod(b, float3(.50, -.76, 0), float3(.66, -.96, 0), .12), 12) }
    ADD(rod(q, float3(0, 0, .345), float3(0, .35, .345), .055), 14) ADD(rod(q, float3(0, 0, .345), float3(.25, .14, .345), .055), 14)
""", (0, -.08, .05), .46, {10: ("glass", 0x6A30F0), 11: ("glass", TEAL), 12: ("ice", 0x7FA0FF), 13: ("lamp", 0xFFD9A0), 14: ("ink", 0x1C1650)}),
    "Phone": ("""
    float3 q = float3((p.x - p.y) * .7071, -(p.x + p.y) * .7071 - .10, p.z);
    float3 c = q - float3(0, -.74, 0); float t = clamp(atan2(c.x, c.y), -.80, .80), k = abs(t) / .80; float body = length(c - float3(sin(t) * 1.02, cos(t) * 1.02, 0)) - .195 - .135 * k * k * (3 - 2 * k); ADD(blown(body, .045) * .85, 10) ADD(blown(body + .125, .04) * .85, 12)
    ADD(max(blown(cyl(float3(abs(q.x) - .74, q.y + .345, q.z), .235, .13, .08)), .012 - body) * .85, 11)
    { float3 a = float3((p.x - p.y) * .7071, (p.x + p.y) * .7071 + .02, p.z); ADD(bow(a, .56, .50, .085), 13) ADD(bow(a, .90, .58, .085), 13) }
""", (.45, .45, 0), .55, {10: ("glass", BLUE), 11: ("glass", TEAL), 12: ("glass", VIOLET), 13: ("lamp", WARM)}),
    "Music": ("""
    float2 l = float2(-.42, -.56), r = float2(.56, -.36);
    float a = rod(p, float3(-.17, -.52, 0), float3(-.17, .58, 0), .125), b = rod(p, float3(.81, -.32, 0), float3(.81, .80, 0), .125);
    float3 q = p - float3(.32, .62, 0); q.y -= .225 * q.x; float beam = box(q, float3(.615, .215, .17), .12) * .95; float frame = smin(min(a, b), beam, .06), heads = 9;
    for (int i = 0; i < 2; i++) { float2 c = i ? r : l; float3 k = p - float3(c.x + .02, c.y - .06, .02); k = float3(rot(k.xy, .35), k.z); heads = min(heads, egg(k, float3(.38, .29, .27))); ADD(egg(k, float3(.19, .145, .13)), 13) }
    ADD(blown(heads, .045), 11) ADD(max(blown(frame, .045), .012 - heads), 10)
""", "(p.x > .07 ? float3(.58, -.42, .02) : float3(-.40, -.62, .02))", .30, {10: ("glass", VIOLET), 11: ("glass", BLUE), 13: ("lamp", WARM)}),
    "Maps": ("""
    { float x = p.x; float t = abs(fract((x + .96) / 1.28) - .5) * 2; float zz = (t - .5) * .44; float3 q = float3(x, p.y + .20 - (t - .5) * .10, p.z + .14 - zz);
      ADD(blown(push(box2(q.xy, float2(.98, .70), .12), q.z, .115, .09), .04) * .80, x < -.32 || x > .32 ? 11 : 10)
      float road = abs(q.y + .16 + .20 * sin(x * 3.2 + .6)) - .07; ADD(max(push(road * .8, q.z - .12, .035, .03), box2(q.xy, float2(.90, .62), .1)) * .80, 12) }
    { float3 q = p - float3(.22, .42, .46); ADD(blown(pin(q + float3(0, .86, 0), .05, .41, .86), .045), 14) ADD(length(q) - .20, 13) }
""", (.22, .42, .46), .36, {10: ("glass", BLUE), 11: ("glass", TEAL), 12: ("ice", ICE), 13: ("lamp", WARM), 14: ("glass", VIOLET)}),
    "Photos": ("""
    { float3 q = p - float3(.16, .12, -.30); q = float3(rot(q.xy, -.20), q.z); ADD(blown(push(box2(q.xy, float2(.78, .76), .18), q.z, .13, .10), .04), 14) }
    { float3 q = p - float3(-.08, -.10, .08); float f = push(box2(q.xy, float2(.86, .82), .22), q.z, .17, .13); ADD(blown(f, .045), 10)
      float in_ = box2(q.xy - float2(0, .02), float2(.68, .62), .12), m1 = tri2(q.xy, float2(-.56, -.50), float2(-.20, .16), float2(.22, -.50)) - .06, m2 = tri2(q.xy, float2(-.06, -.50), float2(.30, -.04), float2(.58, -.50)) - .06;
      ADD(push(m1, q.z - .235, .055, .045), 15) ADD(push(m2, q.z - .30, .07, .05), 12) ADD(egg(q - float3(.32, .33, .20), float3(.185, .185, .13)), 13) }
""", (.24, .23, .28), .50, {10: ("glass", BLUE), 11: ("glass", TEAL), 12: ("ice", 0x9FD8F0), 13: ("lamp", WARM), 14: ("glass", VIOLET), 15: ("ice", 0x2FA9C4)}),
    "Mail": ("""
    ADD(blown(push(box2(p.xy + float2(0, .08), float2(1.0, .70), .24), p.z, .21, .16), .045), 10) ADD(box(p - float3(0, -.16, -.02), float3(.74, .44, .035), .03), 12)
    { float d = tri2(p.xy + float2(0, .08), float2(-.78, .54), float2(.78, .54), float2(0, -.10)) - .11; ADD(blown(push(d, p.z - .29, .07, .06), .035), 11) }
    ADD(ball(p - float3(0, .12, .36), .17), 13)
""", (0, .12, .30), .50, {10: ("glass", BLUE), 11: ("glass", VIOLET), 12: ("ice", 0x9DB6FF), 13: ("lamp", WARM)}),
    "Calendar": ("""
    float3 q = p + float3(0, .07, 0); float d = box2(q.xy, float2(.90, .88), .26); ADD(blown(push(d, q.z, .22, .16), .05), q.y > .34 ? 11 : 10)
    ADD(rod(float3(abs(q.x) - .44, q.y, q.z), float3(0, .76, .14), float3(0, 1.0, .14), .10), 14)
    { float2 c = float2(clamp(round(q.x / .40), -1.0, 1.0), clamp(round((q.y + .30) / .38), -1.0, 1.0)); bool big = c.x > .5 && c.y < .5 && c.y > -.5; if (!big) ADD(egg(q - float3(c.x * .40, c.y * .38 - .30, .23), float3(.095, .095, .07)), 12) ADD(egg(q - float3(.42, -.32, .23), float3(.21, .21, .16)), 13) }
""", (.42, -.39, .24), .46, {10: ("glass", BLUE), 11: ("glass", VIOLET), 12: ("ice", ICE), 13: ("lamp", WARM), 14: ("ice", 0x7FA0FF)}),
    "Video": ("""
    { float3 q = p + float3(0, .30, 0); ADD(blown(push(box2(q.xy, float2(.98, .60), .20), q.z, .22, .15)), 10) ADD(push(tri2(q.xy, float2(-.17, .25), float2(-.17, -.25), float2(.27, 0)) - .10, q.z - .22, .11, .08), 13) }
    { float3 q = p - float3(-.92, .36, 0); q = float3(rot(q.xy, .24), q.z) - float3(.95, .17, 0); float s = fract((q.x - .55 * q.y) / .54 + .12); ADD(blown(push(box2(q.xy, float2(.97, .175), .10), q.z, .20, .09), .045), s < .5 ? 11 : 14) }
""", (0, -.30, .26), .52, {10: ("glass", VIOLET), 11: ("glass", BLUE), 13: ("lamp", WARM), 14: ("glass", 0x5CD8E8)}),
    "Browser": ("""
    { float3 q = p; float n = noise(q * 1.55 + float3(3.2, 1.1, 5.4)) + .4 * noise(q * 4.1); ADD(blown(length(q) - .90, .05), n > .10 ? 11 : 10) ADD(length(q) - .26, 13) }
    { float3 q = float3(rot(p.xy, .36), p.z); q = float3(q.x, rot(q.yz, -.52)); float r = length(q.xz) - 1.13; float d = length(float2(max(abs(r) - .06, 0.0), q.y)) - .085; ADD(d * .95, 14) }
""", (0, 0, 0), .80, {10: ("glass", BLUE), 11: ("glass", TEAL), 13: ("lamp", WARM), 14: ("glass", VIOLET)}),
    "Files": ("""
    { float3 q = p - float3(0, .06, -.24); float d = min(box2(q.xy + float2(0, .10), float2(.92, .66), .18), box2(q.xy - float2(-.48, .52), float2(.44, .28), .16)); ADD(blown(push(d, q.z, .12, .09), .04), 11) }
    { float3 q = p - float3(.04, .22, .02); q = float3(rot(q.xy, .06), q.z); ADD(push(box2(q.xy, float2(.74, .56), .12), q.z, .05, .04), 12) ADD(rod(q, float3(-.44, .34, .07), float3(.10, .34, .07), .05), 14) }
    { float3 q = p - float3(0, -.30, .27); q = float3(q.x * (1 - .05 * q.y), rot(q.yz, -.10)); ADD(blown(push(box2(q.xy, float2(1.0, .52), .20), q.z, .15, .12), .045) * .93, 10) ADD(push(box2(q.xy + float2(0, .04), float2(.30, .10), .09), q.z - .15, .07, .06) * .93, 13) }
""", (0, -.34, .42), .55, {10: ("glass", BLUE), 11: ("glass", VIOLET), 12: ("ice", ICE), 13: ("lamp", WARM), 14: ("ink", 0x4C60D0)}),
    "Settings": ("""
    { float a = atan2(p.x, p.y), k = 6.28319 / 8; a -= k * round(a / k); float r = length(p.xy); float2 q = float2(r * sin(a), r * cos(a)); float d = smin(r - .74, box2(q - float2(0, .80), float2(.185 - .10 * (q.y - .8), .20), .09), .10); ADD(blown(push(d * .95, p.z, .24, .14), .05), 10) }
    ADD(hoop(p - float3(0, 0, .27), .43, .10), 11) ADD(egg(p - float3(0, 0, .22), float3(.27, .27, .20)), 13)
""", (0, 0, .24), .52, {10: ("glass", BLUE), 11: ("glass", VIOLET), 13: ("lamp", WARM)}),
    "Store": ("""
    { float3 q = p + float3(0, .28, 0); q.x *= 1 + .16 * q.y; float d = box2(q.xy, float2(.93, .70), .20); ADD(blown(push(d, q.z, .30, .18)) * .88, q.y < -.36 ? 10 : 11) ADD(push(star2(q.xy, .33, .50) - .07, q.z - .30, .10, .07) * .88, 13) }
    { float3 q = p - float3(0, .50, 0); float d = q.y > 0 ? hoop(q, .37, .10) : length(float2(abs(q.x) - .37, q.z)) - .10; ADD(max(blown(d, .05), -q.y - .05), 14) }
""", (0, -.28, .32), .52, {10: ("glass", BLUE), 11: ("glass", TEAL), 13: ("lamp", WARM), 14: ("glass", VIOLET)}),
    "Notes": ("""
    { float3 q = p - float3(-.02, -.12, -.24); ADD(blown(push(box2(q.xy, float2(.84, .84), .20), q.z, .11, .08), .04), 11) }
    { float3 q = p - float3(-.08, .02, .04); ADD(blown(push(box2(q.xy, float2(.84, .86), .20), q.z, .15, .11), .045), 10) for (int i = 0; i < 3; i++) ADD(rod(q, float3(-.52, .44 - .34 * i, .16), float3(i == 0 ? .50 : (i == 1 ? .12 : -.08), .44 - .34 * i, .16), .062), 12) }
    { float3 a = float3(.90, .66, .38), b = float3(.34, -.42, .38), n = normalize(b - a); float t = dot(p - a, n), r = length(p - a - n * t); float L = length(b - a);
      ADD(blown(push(r - .155, t - L * .5, L * .5 + .06, .07), .045), 14) ADD(max((r - .150 + (t - L - .07) * .46) * .90, max(L + .07 - t, t - L - .34)), 13) }
""", (.26, -.58, .38), .42, {10: ("glass", BLUE), 11: ("glass", VIOLET), 12: ("ice", ICE), 13: ("lamp", WARM), 14: ("glass", TEAL)}),
    "Calculator": ("""
    ADD(blown(push(box2(p.xy, float2(.78, 1.0), .24), p.z, .24, .17)), 10)
    ADD(push(box2(p.xy - float2(0, .62), float2(.56, .21), .10), p.z - .24, .06, .05), 13)
    { float2 c = float2(clamp(round(p.x / .40), -1.0, 1.0), clamp(round((p.y + .24) / .37), -1.0, 1.0)); float3 q = p - float3(c.x * .40, c.y * .37 - .24, .25);
      if (c.x > .5 && c.y < .5) { float3 w = p - float3(.40, -.425, .25); ADD(push(box2(w.xy, float2(.155, .325), .11), w.z, .09, .07), 14) } else ADD(push(box2(q.xy, float2(.155, .14), .10), q.z, .09, .07), c.x > .5 ? 14 : 12) }
""", (0, .62, .26), .50, {10: ("glass", BLUE), 12: ("ice", ICE), 13: ("lamp", WARM), 14: ("ice", 0x35B8D8)}),
    "Games": ("""
    float body; { float3 q = float3(abs(p.x), p.y, p.z); float d = box2(q.xy - float2(0, .14), float2(.80, .44), .36); float2 g = rot(q.xy - float2(.74, -.32), .26); d = smin(d, box2(g, float2(.23, .42), .22), .26); body = push(d, q.z, .27, .20) * .95; ADD(blown(body), 10) ADD(max(blown(box(q - float3(.50, .58, -.04), float3(.21, .17, .16), .11), .045), .012 - body), 11) }
    { float2 q = abs(p.xy - float2(-.48, .16)); ADD(push(min(box2(q, float2(.25, .088), .05), box2(q, float2(.088, .25), .05)), p.z - .27, .085, .06), 12) }
    { float3 q = p - float3(.48, .16, .29); float2 c = abs(q.x) > abs(q.y) ? float2(sign(q.x), 0) : float2(0, sign(q.y)); ADD(egg(q - float3(c * .20, 0), float3(.11, .11, .09)), c.x > .5 ? 13 : (c.y > .5 ? 14 : 12)) }
""", (.68, .16, .29), .42, {10: ("glass", VIOLET), 11: ("glass", TEAL), 12: ("ice", ICE), 13: ("lamp", WARM), 14: ("ice", 0x35B8D8)}),
    "Health": ("""
    ADD(blown(push(heart2(float2(p.x, p.y + .98) / 1.72) * 1.72, p.z, .32, .28)) * .95, 10)
    { float2 k[6] = {float2(-.62, .02), float2(-.30, .02), float2(-.13, .30), float2(.10, -.30), float2(.26, .02), float2(.62, .02)}; for (int i = 0; i < 5; i++) ADD(rod(p, float3(k[i], .34), float3(k[i + 1], .34), .066), 13) }
""", (0, 0, .34), .60, {10: ("glass", VIOLET), 13: ("lamp", WARM)}),
    "Contacts": ("""
    float body = push(box2(p.xy, float2(.80, .95), .22), p.z, .23, .16); ADD(blown(body), p.x < -.48 ? 11 : 10)
    { float y = p.y - .52 * clamp(round(p.y / .52), -1.0, 1.0); ADD(max(box(float3(p.x - .86, y, p.z), float3(.14, .18, .13), .08), .012 - body), p.y > .26 ? 13 : (p.y < -.26 ? 15 : 14)) }
    { float3 q = p - float3(.16, 0, .25); ADD(egg(q - float3(0, .30, 0), float3(.24, .24, .17)), 12) float3 k = q - float3(0, -.46, 0); ADD(max(egg(k, float3(.42, .42, .17)), -k.y - .02) , 12) }
""", (.86, .52, 0), .42, {10: ("glass", BLUE), 11: ("glass", VIOLET), 12: ("ice", ICE), 13: ("lamp", WARM), 14: ("ice", 0x35B8D8), 15: ("ice", 0x8C6CFF)}),
    "Wallet": ("""
    { float3 q = p - float3(-.10, .34, .02); q = float3(rot(q.xy, .12), q.z); ADD(push(box2(q.xy, float2(.70, .46), .12), q.z + .10, .045, .035), 12) q = p - float3(.04, .24, .08); q = float3(rot(q.xy, .05), q.z); ADD(push(box2(q.xy, float2(.74, .46), .12), q.z, .045, .035), 15) }
    { float3 q = p + float3(0, .20, 0); ADD(blown(push(box2(q.xy, float2(1.0, .66), .22), q.z - .28, .13, .11), .045), 10) ADD(blown(push(box2(q.xy - float2(0, .02), float2(.98, .66), .22), q.z + .24, .11, .09), .04), 14)
      ADD(blown(push(box2(q.xy - float2(.78, .04), float2(.34, .20), .18), q.z - .49, .08, .07), .035), 11) ADD(egg(q - float3(.64, .04, .56), float3(.12, .12, .09)), 13) }
""", (.64, -.16, .50), .46, {10: ("glass", BLUE), 11: ("glass", VIOLET), 12: ("ice", 0x35B8D8), 13: ("lamp", WARM), 14: ("glass", VIOLET), 15: ("ice", ICE)}),
    "Bank": ("""
    ADD(blown(box(p + float3(0, .80, 0), float3(1.0, .15, .40), .10), .045), 10) ADD(max(blown(box(p + float3(0, .58, 0), float3(.88, .11, .33), .07), .04), -.65 - p.y), 11)
    { float x = p.x - .46 * clamp(round((p.x + .23) / .46), -1.0, 2.0) + .23; ADD(cyl(float3(x, p.y + .10, p.z - .06), .115, .37, .05), 12) }
    ADD(blown(push(tri2(p.xy, float2(-.86, .38), float2(.86, .38), float2(0, .90)) - .12, p.z, .38, .12), .05), 10)
    ADD(egg(p - float3(0, .57, .38), float3(.18, .18, .12)), 13)
""", (0, .57, .36), .50, {10: ("glass", BLUE), 11: ("glass", VIOLET), 12: ("ice", 0xC8D8FF), 13: ("lamp", WARM)}),
    "Shopping": ("""
    { float3 q = p - float3(.20, .04, 0); q.x *= 1 - .22 * q.y; ADD(blown(push(box2(q.xy, float2(.70, .37), .14), q.z, .34, .13), .05) * .85, 10) float x = q.x - .34 * clamp(round(q.x / .34), -1.0, 1.0); ADD(rod(float3(x, q.y, q.z), float3(0, .15, .35), float3(0, -.15, .35), .055) * .85, 12) }
    { float3 q = p - float3(.02, .50, -.02); q = float3(rot(q.xy, -.10), q.z); ADD(blown(box(q, float3(.24, .36, .20), .07), .04), 11) q = p - float3(.50, .54, .04); q = float3(rot(q.xy, .12), q.z); ADD(box(q, float3(.20, .38, .17), .07), 13) }
    { float d = rod(p, float3(-.98, .68, 0), float3(-.72, .68, 0), .085); d = min(d, rod(p, float3(-.72, .68, 0), float3(-.40, -.54, 0), .085)); d = min(d, rod(p, float3(-.40, -.54, 0), float3(.72, -.54, 0), .085)); ADD(blown(d, .04), 14) }
    { float x = abs(p.x - .16) - .44; float3 q = float3(x, p.y + .82, p.z - .10); ADD(blown(disc(q, .19, .12, .08), .04), 11) ADD(egg(q - float3(0, 0, .12), float3(.08, .08, .06)), 12) }
""", (.50, .50, .06), .55, {10: ("glass", BLUE), 11: ("glass", TEAL), 12: ("ice", ICE), 13: ("lamp", WARM), 14: ("glass", VIOLET)}),
    "Food": ("""
    { float3 q = p - float3(0, .20, 0); float d = egg(q, float3(.96, .66, .86)); float k = -q.y; ADD(blown(-smin(-d, -k, .16), .05), 10) }
    for (int i = 0; i < 6; i++) { float a[6] = {-.95, -.30, .38, -.62, .05, .85}, b[6] = {.62, .72, .62, 1.05, 1.12, 1.0}; float3 n = float3(sin(a[i]) * cos(b[i]), sin(b[i]), cos(a[i]) * cos(b[i])); ADD(egg(p - float3(0, .20, 0) - n * float3(.96, .66, .86), float3(.075, .055, .06)), 12) }
    { float3 q = p - float3(0, .10, 0); float t = atan2(q.x, q.z); float3 k = float3(q.x, q.y + .045 * sin(9 * t), q.z); ADD(cyl(k, .99, .06, .055) * .75, 15) }
    { float3 q = p + float3(0, .06, 0); float2 z = rot(q.xz, .785); float dr = max(0.0, abs(z.x) + abs(z.y) - 1.05); ADD(box(float3(z.x, q.y + dr * .45, z.y), float3(.76, .04, .76), .035) * .75, 13) }
    ADD(blown(cyl(p + float3(0, .26, 0), .93, .14, .11), .045), 11)
    ADD(blown(cyl(p + float3(0, .60, 0), .92, .19, .17), .05), 10)
""", (0, -.06, .8), .60, {10: ("glass", BLUE), 11: ("glass", VIOLET), 12: ("ice", ICE), 13: ("lamp", WARM), 15: ("ice", 0x28AFC0)}),
    "Flights": ("""
    float3 q = float3(rot(p.xy, .70 * -1), p.z); float v_ = abs(q.x); float body = egg(q, float3(.26, 1.12, .27));
    ADD(blown(body, .05), 10)
    ADD(max(blown(push(box2(float2(v_ - .46, q.y + .62 * v_ - .20), float2(.50, .22), .12), q.z, .10, .08), .035), .012 - body) * .80, 11)
    ADD(max(blown(push(box2(float2(v_ - .20, q.y + .55 * v_ + .74), float2(.28, .14), .09), q.z, .08, .06), .03), .012 - body) * .80, 11)
    ADD(box(float3(q.x, q.y + .84 , q.z - .22), float3(.05, .16, .20), .045), 14)
    ADD(blown(rod(float3(v_, q.y, q.z), float3(.48, .06, .12), float3(.48, -.16, .12), .10), .04), 14)
    { float y = q.y - .24 * clamp(round(q.y / .24), -1.0, 2.0); ADD(egg(float3(q.x, y, q.z - .25), float3(.085, .085, .06)), 13) }
""", "float3(.62 * clamp((p.x * .64 + p.y * .77), -.3, .5), .77 * clamp((p.x * .64 + p.y * .77), -.3, .5), .25)", .28, {10: ("glass", BLUE), 11: ("glass", TEAL), 13: ("lamp", WARM), 14: ("glass", VIOLET)}),
    "Car": ("""
    { float3 q = p - float3(0, .32, -.10); q.x *= 1 + .26 * q.y; float cab = push(box2(q.xy, float2(.72, .44), .22), q.z, .42, .18), low = box(p - float3(0, -.24, .06), float3(1.0, .38, .52), .24); ADD(blown(smin(cab, low, .05), .05) * .88, 10) ADD(push(box2(q.xy - float2(0, .04), float2(.53, .25), .13), q.z - .42, .05, .04) * .88, 12) }
    { float3 q = float3(abs(p.x) - .66, p.y + .16, p.z - .56); ADD(egg(q, float3(.19, .19, .12)), 13) ADD(blown(box(float3(abs(p.x) - .68, p.y + .74, p.z - .06), float3(.18, .22, .32), .11), .045), 11) }
    ADD(box(p - float3(0, -.46, .56), float3(.70, .07, .07), .06), 14) ADD(blown(box(float3(abs(p.x) - .93, p.y - .20, p.z - .18), float3(.14, .11, .11), .085), .035), 11)
""", "float3(p.x > 0 ? .66 : -.66, -.16, .56)", .40, {10: ("glass", BLUE), 11: ("glass", VIOLET), 12: ("ice", 0xA8E4F4), 13: ("lamp", WARM), 14: ("ice", 0x35B8D8)}),
    "Train": ("""
    { float3 q = p - float3(0, .12, 0); ADD(blown(push(box2(q.xy, float2(.76, .86), .34), q.z, .40, .20)), q.y < -.30 ? 11 : 10) ADD(push(box2(q.xy - float2(0, .14), float2(.56, .29), .13), q.z - .40, .06, .05), 12) ADD(box(q - float3(0, .62, .40), float3(.27, .07, .06), .055), 14)
      ADD(egg(float3(abs(q.x) - .46, q.y + .54, q.z - .41), float3(.15, .15, .10)), 13) }
    { float3 q = float3(abs(p.x), p.y, p.z); float d = min(rod(q, float3(.44, -.80, .12), float3(.70, -1.0, .12), .085), rod(p, float3(-.44, -.86, .12), float3(.44, -.86, .12), .07)); ADD(d, 15) }
""", "float3(p.x > 0 ? .46 : -.46, -.42, .41)", .38, {10: ("glass", TEAL), 11: ("glass", BLUE), 12: ("ice", 0xBDEBFA), 13: ("lamp", WARM), 14: ("ice", ICE), 15: ("ice", 0x7466F0)}),
    "Travel": ("""
    float body; { float3 q = p + float3(0, .10, 0); body = push(box2(q.xy, float2(.78, .70), .24), q.z, .28, .17); ADD(blown(body), 10) float x = q.x - .40 * clamp(round(q.x / .40), -1.0, 1.0); ADD(rod(float3(x, q.y, q.z), float3(0, -.42, .28), float3(0, .42, .28), .055), 14) }
    { float d = min(rod(float3(abs(p.x), p.y, p.z), float3(.30, .55, -.04), float3(.30, 1.02, -.04), .065), rod(p, float3(-.30, 1.04, -.04), float3(.30, 1.04, -.04), .085)); ADD(max(blown(d, .04), .012 - body), 11) }
    { float3 q = float3(abs(p.x) - .46, p.y + .90, p.z - .06); ADD(blown(disc(q, .20, .13, .07), .04), 11) ADD(disc(q - float3(0, 0, .12), .08, .05, .03), 12) }
    ADD(disc(p - float3(.40, -.30, .35), .21, .08, .06), 13)
""", (.40, -.30, .34), .46, {10: ("glass", TEAL), 11: ("glass", VIOLET), 12: ("ice", ICE), 13: ("lamp", WARM), 14: ("ice", 0x2E86E8)}),
    "Fitness": ("""
    float3 q = float3(rot(p.xy, .62), p.z); q = float3(rot(q.xz, -.35).x, q.y, rot(q.xz, -.35).y); float v_ = abs(q.x); float big = cyl(float3(q.y, v_ - .56, q.z), .52, .165, .11);
    ADD(blown(big), 10) ADD(max(blown(cyl(float3(q.y, v_ - .85, q.z), .38, .135, .09), .045), .012 - big), 11) ADD(max(rod(q, float3(-.36, 0, 0), float3(.36, 0, 0), .10), .012 - big), 13)
""", (0, 0, 0), .55, {10: ("glass", BLUE), 11: ("glass", VIOLET), 13: ("lamp", WARM)}),
    "News": ("""
    ADD(blown(box(p - float3(.74, -.16, -.14), float3(.26, .74, .12), .10), .04), 11)
    { float3 q = p - float3(-.10, 0, .06); ADD(blown(push(box2(q.xy, float2(.80, .95), .16), q.z, .17, .12)), 10) ADD(push(box2(q.xy - float2(0, .62), float2(.58, .15), .08), q.z - .17, .06, .05), 13) ADD(push(box2(q.xy - float2(-.31, .10), float2(.25, .24), .08), q.z - .17, .06, .05), 14)
      for (int i = 0; i < 4; i++) { float y = .24 - .27 * i; ADD(rod(q, float3(i < 2 ? .16 : -.52, y, .18), float3(i == 3 ? .20 : .52, y, .18), .052), 12) } }
""", (-.10, .62, .24), .50, {10: ("glass", BLUE), 11: ("glass", VIOLET), 12: ("ice", ICE), 13: ("lamp", WARM), 14: ("ice", 0x35B8D8)}),
    "Books": ("""
    { float3 q = p - float3(-.66, 0, 0); ADD(blown(box(q, float3(.29, .98, .34), .10)), 10) ADD(box(q - float3(0, .45, .34), float3(.14, .24, .05), .045), 12) ADD(box(q - float3(0, -.62, .34), float3(.17, .055, .05), .045), 12) }
    { float3 q = p - float3(-.08, -.11, .03); ADD(blown(box(q, float3(.27, .87, .34), .10)), 11) ADD(egg(q - float3(0, -.20, .34), float3(.15, .15, .10)), 13) ADD(box(q - float3(0, .52, .34), float3(.14, .055, .05), .045), 12) }
    { float3 q = p - float3(.62, -.03, 0); q = float3(rot(q.xy, -.20), q.z); ADD(blown(box(q, float3(.25, .92, .32), .10)), 14) ADD(box(q - float3(0, .52, .32), float3(.13, .06, .05), .045), 12) ADD(box(q - float3(0, -.56, .32), float3(.13, .06, .05), .045), 12) }
""", (-.08, -.31, .36), .42, {10: ("glass", VIOLET), 11: ("glass", BLUE), 12: ("ice", ICE), 13: ("lamp", WARM), 14: ("glass", TEAL)}),
    "Recorder": ("""
    ADD(blown(rod(p, float3(0, .60, 0), float3(0, .12, 0), .37)), 10) ADD(rod(p, float3(0, .56, 0), float3(0, .16, 0), .15), 13)
    { float3 q = p - float3(0, .10, 0); float d = q.y < 0 ? hoop(q, .62, .09) : length(float3(abs(q.x) - .62, max(q.y - .12, 0.0), q.z)) - .09; d = min(d, rod(q, float3(0, -.62, 0), float3(0, -.92, 0), .09)); float foot = box(q - float3(0, -.98, 0), float3(.46, .11, .28), .09); ADD(max(blown(d, .04), .012 - foot), 11) ADD(blown(foot, .045), 14) }
""", (0, .36, 0), .42, {10: ("glass", BLUE), 11: ("glass", VIOLET), 13: ("lamp", WARM), 14: ("glass", TEAL)}),
    "Podcasts": ("""
    float cups = box(float3(abs(p.x) - .80, p.y + .46, p.z - .02), float3(.24, .42, .32), .19); ADD(blown(cups), 10)
    { float3 q = p - float3(0, .05, 0); float d = q.y > 0 ? hoop(q, .82, .115) : length(float3(abs(q.x) - .82, min(q.y + .20, 0.0), q.z)) - .115; ADD(max(blown(d, .045), .012 - cups), 11) }
    ADD(push(tri2(p.xy + float2(0, .36), float2(-.17, .27), float2(-.17, -.27), float2(.28, 0)) - .10, p.z - .04, .15, .10), 13)
""", (0, -.36, .04), .62, {10: ("glass", BLUE), 11: ("glass", VIOLET), 13: ("lamp", WARM)}),
    "Radio": ("""
    float3 q = p + float3(0, .22, 0); float body = push(box2(q.xy, float2(1.0, .66), .24), q.z, .30, .19); ADD(blown(body), 10)
    ADD(hoop(q - float3(-.42, 0, .33), .37, .075), 11) for (int i = 0; i < 7; i++) { float a = i * 1.0472; float2 c = i == 6 ? float2(0) : .20 * float2(cos(a), sin(a)); ADD(egg(q - float3(-.42 + c.x, c.y, .31), float3(.06, .06, .045)), 12) }
    ADD(push(box2(q.xy - float2(.48, .24), float2(.33, .17), .09), q.z - .30, .06, .05), 13) ADD(rod(q, float3(.56, .30, .37), float3(.56, .18, .37), .032), 15) ADD(disc(float3(abs(q.x - .48) - .19, q.y + .26, q.z - .31), .135, .10, .06), 14)
    ADD(max(rod(p, float3(-.44, .42, -.10), float3(.62, .86, -.10), .05), .012 - body), 16) ADD(blown(ball(p - float3(.66, .88, -.10), .15), .035), 11)
""", (.48, .02, .34), .50, {10: ("glass", BLUE), 11: ("glass", VIOLET), 12: ("ice", ICE), 13: ("lamp", WARM), 14: ("ice", 0x35B8D8), 15: ("ink", 0x1C1650), 16: ("ice", 0x7FA0FF)}),
    "TV": ("""
    float3 q = p + float3(0, .14, 0); float body = push(box2(q.xy, float2(1.0, .70), .26), q.z, .29, .19); ADD(blown(body), 10) ADD(push(box2(q.xy - float2(-.17, 0), float2(.66, .50), .18), q.z - .28, .06, .05), 13)
    ADD(push(tri2(q.xy - float2(-.17, 0), float2(-.10, .16), float2(-.10, -.16), float2(.18, 0)) - .06, q.z - .34, .05, .04), 14)
    for (int i = 0; i < 3; i++) ADD(egg(q - float3(.77, .28 - .28 * i, .30), float3(.10, .10, .08)), i == 0 ? 15 : 12)
    { float x = abs(p.x); ADD(max(blown(rod(float3(x, p.y, p.z), float3(.04, .54, 0), float3(.36, .94, 0), .08), .035), .012 - body), 11) ADD(max(blown(rod(float3(x, p.y, p.z), float3(.52, -.80, .05), float3(.64, -.98, .05), .095), .04), .012 - body), 11) }
""", (-.17, -.14, .32), .75, {10: ("glass", BLUE), 11: ("glass", VIOLET), 12: ("ice", ICE), 13: ("lamp", WARM), 14: ("ink", 0x3A2A9C), 15: ("ice", 0x35B8D8)}),
    "Translate": ("""
    { float3 q = p - float3(.38, -.24, -.22); float d = box2(q.xy, float2(.60, .54), .20); d = smin(d, tri2(q.xy, float2(.14, -.40), float2(.46, -.40), float2(.46, -.72)) - .05, .10); ADD(blown(push(d, q.z, .18, .14)), 11)
      float k = rod(q, float3(-.14, .14, .20), float3(.38, .14, .20), .05); k = min(k, rod(q, float3(.12, .28, .20), float3(.12, .20, .20), .05)); k = min(k, rod(q, float3(.24, .12, .20), float3(-.08, -.30, .20), .05)); k = min(k, rod(q, float3(.04, .02, .20), float3(.36, -.30, .20), .05)); ADD(k, 12) }
    { float3 q = p - float3(-.32, .28, .18); float d = box2(q.xy, float2(.64, .60), .22); d = smin(d, tri2(q.xy, float2(-.46, -.44), float2(-.10, -.44), float2(-.46, -.80)) - .05, .10); ADD(blown(push(d, q.z, .21, .16)), 10)
      float3 s = float3(abs(q.x), q.y, q.z); ADD(min(rod(s, float3(0, .32, .23), float3(.25, -.30, .23), .078), rod(s, float3(0, -.08, .23), float3(.15, -.08, .23), .068)), 13) }
""", (-.32, .28, .36), .52, {10: ("glass", BLUE), 11: ("glass", TEAL), 12: ("ice", ICE), 13: ("lamp", WARM)}),
    "School": ("""
    float top; { float3 q = p - float3(0, .30, 0); q = float3(q.x, rot(q.yz, .38)); float2 k = rot(q.xz, .785); top = box(float3(k.x, q.y, k.y), float3(.74, .095, .74), .07); ADD(blown(top, .04), 10) ADD(egg(q - float3(0, .11, 0), float3(.12, .08, .12)), 13) }
    { float3 q = p - float3(0, -.22, -.06); ADD(max(blown(cyl(q, .56, .40, .16)), .012 - top), 11) }
    { float d = rod(p, float3(0, .43, .04), float3(.72, .20, .44), .045); d = min(d, rod(p, float3(.72, .20, .44), float3(.72, -.24, .44), .045)); ADD(d, 13) float3 q = p - float3(.72, -.44, .44); ADD(cyl(q, .10 + .05 * clamp(-q.y * 4, -1.0, 1.0), .20, .05) * .8, 13) }
""", (.62, .10, .40), .40, {10: ("glass", BLUE), 11: ("glass", VIOLET), 13: ("lamp", WARM)}),
    "Drawing": ("""
    { float d = length(p.xy * float2(.92, 1.06)) - .88; d = -smin(-d, length(p.xy - float2(.34, -.78)) - .25, .16); d = max(d, .13 - length(p.xy - float2(.42, -.26))); ADD(blown(push(d, p.z, .17, .13)) * .9, 10) }
    ADD(egg(p - float3(-.52, .16, .17), float3(.19, .19, .13)), 13) ADD(egg(p - float3(-.16, .52, .17), float3(.19, .19, .13)), 12) ADD(egg(p - float3(-.46, -.34, .17), float3(.19, .19, .13)), 14) ADD(egg(p - float3(.30, .50, .17), float3(.17, .17, .12)), 15)
    { float3 a = float3(.96, .90, .45), b = float3(.10, -.36, .40); float3 n = normalize(b - a); float s = dot(p - a, n), r = length(p - a - n * s); float L = length(b - a); float k = s < L * .62 ? .085 : (s < L * .80 ? .10 : .10 * sqrt(max(0.0, 1 - (s - L * .80) / (L * .24)))); float d = max(r - k, max(-s, s - L * 1.03)) * .7; ADD(s < L * .60 ? blown(d, .03) : d, s < L * .62 ? 11 : (s < L * .78 ? 12 : 13)) }
""", (-.52, .16, .17), .42, {10: ("glass", BLUE), 11: ("glass", TEAL), 12: ("ice", ICE), 13: ("lamp", WARM), 14: ("ice", 0x35B8D8), 15: ("ice", 0x9C7CFF)}),
    "Recipes": ("""
    float pot; { float3 q = p + float3(0, .50, 0); pot = cyl(q, .78, .40, .20); ADD(blown(pot), 10) ADD(max(blown(rod(float3(abs(q.x), q.y, q.z), float3(.74, .22, 0), float3(1.0, .22, 0), .105), .04), .012 - pot), 11) }
    { float3 q = p + float3(0, .04, 0); float d = max(egg(q, float3(.80, .30, .80)), -q.y - .02); d = smin(cyl(q, .84, .075, .06), d, .05); ADD(max(blown(d, .045), .012 - pot), 11) ADD(egg(q - float3(0, .36, 0), float3(.17, .14, .17)), 13) }
    ADD(steam(p - float3(-.42, .66, 0), .20), 12) ADD(steam(p - float3(0, .80, 0), .20), 12) ADD(steam(p - float3(.42, .66, 0), .20), 12)
""", (0, .32, 0), .55, {10: ("glass", BLUE), 11: ("glass", VIOLET), 12: ("ice", 0x9DB6FF), 13: ("lamp", WARM)}),
    "Coffee": ("""
    { float3 q = p - float3(-.10, -.18, 0); float k = clamp((q.y + .5) / 1.0, 0.0, 1.0); float cup = cyl(q, .48 + .16 * sqrt(k), .52, .16) * .85, in_ = cyl(q - float3(0, .12, 0), .40 + .16 * sqrt(k), .56, .12) * .85; ADD(max(cup, -in_), 10) ADD(cyl(q - float3(0, .20, 0), .50, .07, .04), 13)
      ADD(max(hoop(q - float3(.66, .06, 0), .24, .08), .012 - cup), 11) ADD(push(heart2(float2(q.x, q.y + .22) / .42) * .42, abs(q.z) - .62, .07, .05) * .9, 12) }
    ADD(blown(cyl(p + float3(.04, .82, 0), .94, .085, .07), .035), 14)
    ADD(steam(p - float3(-.32, .72, 0), .20), 15) ADD(steam(p - float3(.10, .76, 0), .20), 15)
""", (-.10, .02, 0), .60, {10: ("glass", BLUE), 11: ("glass", VIOLET), 12: ("ice", ICE), 13: ("lamp", WARM), 14: ("glass", TEAL), 15: ("ice", 0x9DB6FF)}),
    "Tickets": ("""
    { float3 q = p - float3(.10, .26, -.20); q = float3(rot(q.xy, -.24), q.z); float d = max(box2(q.xy, float2(.92, .48), .14), .17 - length(float2(abs(q.x) - .94, q.y))); ADD(blown(push(d, q.z, .12, .09), .04), 11) }
    { float3 q = p - float3(-.04, -.18, .14); q = float3(rot(q.xy, .16), q.z); float d = max(box2(q.xy, float2(.96, .50), .14), .17 - length(float2(abs(q.x) - .98, q.y))); ADD(blown(push(d, q.z, .15, .11), .045), 10) ADD(push(star2(q.xy - float2(-.20, 0), .24, .50) - .06, q.z - .15, .08, .06), 13)
      float y = q.y - .22 * clamp(round(q.y / .22), -1.0, 1.0); ADD(egg(float3(q.x - .46, y, q.z - .15), float3(.05, .07, .05)), 12) }
""", (-.24, -.21, .30), .50, {10: ("glass", BLUE), 11: ("glass", VIOLET), 12: ("ice", ICE), 13: ("lamp", WARM)}),
    "Flashlight": ("""
    float3 q = float3(rot(p.xy, -.72), p.z); q.y += .06; float R = length(q.xz);
    float k_ = clamp((q.y + .10) / .34, 0.0, 1.0), head = push(R - mix(.235, .43, k_), q.y - .09, .22, .05) * .80; ADD(max(blown(cyl(q + float3(0, .56, 0), .235, .48, .10)), .012 - head), 10)
    ADD(blown(head), 11) ADD(max(blown(cyl(q - float3(0, .33, 0), .46, .08, .06), .04), .012 - head), 14)
    ADD(egg(q - float3(0, .38, 0), float3(.36, .18, .36)), 13) { float3 k = float3(abs(q.x), q.y, q.z); ADD(rod(k, float3(0, .76, 0), float3(0, 1.0, 0), .08), 13) ADD(rod(k, float3(.42, .64, 0), float3(.58, .83, 0), .08), 13) }
    ADD(egg(q - float3(0, -.40, .23), float3(.09, .14, .08)), 12)
""", "float3(.24, .27, 0)", .60, {10: ("glass", BLUE), 11: ("glass", VIOLET), 12: ("ice", ICE), 13: ("lamp", WARM), 14: ("glass", TEAL)}),
    "Compass": ("""
    float3 q = p + float3(0, .10, 0); float body = disc(q, .88, .23, .17); ADD(blown(body), 10) ADD(hoop(q - float3(0, 0, .20), .70, .05), 11)
    ADD(max(blown(hoop(p - float3(0, .98, 0), .16, .07), .03), .012 - body), 11)
    { float a = atan2(q.x, q.y); a -= 1.5708 * round(a / 1.5708); float r = length(q.xy); ADD(rod(float3(r * sin(a), r * cos(a), q.z), float3(0, .48, .23), float3(0, .55, .23), .048), 12) }
    { float2 k = rot(q.xy, .62); float d = tri2(float2(k.x, abs(k.y)), float2(-.14, 0), float2(.14, 0), float2(0, .46)) - .04; ADD(push(d, q.z - .28, .06, .045), k.y > 0 ? 13 : 14) } ADD(egg(q - float3(0, 0, .35), float3(.09, .09, .06)), 12)
""", (-.14, .08, .30), .50, {10: ("glass", BLUE), 11: ("glass", VIOLET), 12: ("ice", ICE), 13: ("lamp", WARM), 14: ("ice", 0x35B8D8)}),
    "Scanner": ("""
    ADD(blown(push(box2(p.xy, float2(.56, .80), .13), p.z, .15, .11)), 10) for (int i = 0; i < 4; i++) { float y = .52 - .24 * i - (i > 1 ? .26 : 0); ADD(rod(p, float3(-.32, y, .15), float3(i == 3 ? .06 : .32, y, .15), .05), 12) }
    { float2 q = abs(p.xy) - .66; if (q.y > q.x) q = q.yx; float d = q.y > 0 ? length(float2(length(q) - .24, p.z)) : length(float3(q.x - .24, max(-q.y - .16, 0.0), p.z)); ADD(blown(d - .105, .04), 11) }
    ADD(rod(p, float3(-.96, -.02, .22), float3(.96, -.02, .22), .09), 13)
""", (0, -.02, .22), .55, {10: ("glass", BLUE), 11: ("glass", VIOLET), 12: ("ice", ICE), 13: ("lamp", WARM)}),
    "Passwords": ("""
    float body; { float3 q = p + float3(0, .34, 0); body = push(box2(q.xy, float2(.80, .62), .24), q.z, .32, .20); ADD(blown(body), 10) ADD(disc(q - float3(0, .10, .32), .18, .06, .05), 13) ADD(push(box2(q.xy + float2(0, .15), float2(.08, .20), .06), q.z - .32, .06, .05), 13) }
    { float3 q = p - float3(0, .40, 0); float d = q.y > 0 ? hoop(q, .46, .13) : length(float2(abs(q.x) - .46, q.z)) - .13; ADD(max(blown(max(d, -q.y - .4), .045), .012 - body), 11) }
""", (0, -.28, .30), .50, {10: ("glass", BLUE), 11: ("glass", VIOLET), 13: ("lamp", WARM)}),
    "Security": ("""
    float2 q = p.xy - float2(0, .14); ADD(blown(push(shield(q, 1.05), p.z, .20, .15)) * .95, 10) ADD(blown(push(shield(q - float2(0, .02), .76), p.z - .27, .06, .05), .03) * .95, 11)
    ADD(min(rod(p, float3(-.30, .08, .36), float3(-.07, -.17, .36), .088), rod(p, float3(-.07, -.17, .36), float3(.34, .34, .36), .088)), 13)
""", (0, .06, .32), .55, {10: ("glass", BLUE), 11: ("glass", TEAL), 13: ("lamp", WARM)}),
    "Assistant": ("""
    ADD(blown(push(glint(p.xy - float2(-.20, -.10), .82), p.z, .22, .16), .045) * .8, 10) ADD(ball(p - float3(-.20, -.10, 0), .15), 13)
    ADD(push(glint(p.xy - float2(.64, .66), .33), p.z - .08, .13, .09) * .8, 13) ADD(blown(push(glint(p.xy - float2(.66, -.58), .36), p.z - .10, .14, .10), .035) * .8, 11)
""", (-.20, -.10, 0), .55, {10: ("glass", VIOLET), 11: ("glass", TEAL), 13: ("lamp", WARM)}),
    "Search": ("""
    float3 q = p - float3(-.22, .22, 0); float ring = hoop(q, .60, .15); ADD(blown(ring), 10) ADD(max(egg(q, float3(.58, .58, .10)), .012 - ring), 14)
    { float2 n = float2(.7071, -.7071); ADD(max(rod(p, float3(-.22 + n.x * .74, .22 + n.y * .74, 0), float3(-.22 + n.x * .90, .22 + n.y * .90, 0), .13), .012 - ring), 13) ADD(blown(rod(p, float3(-.22 + n.x * 1.10, .22 + n.y * 1.10, 0), float3(-.22 + n.x * 1.44, .22 + n.y * 1.44, 0), .175)), 11) }
""", (.36, -.36, 0), .50, {10: ("glass", BLUE), 11: ("glass", VIOLET), 13: ("lamp", WARM), 14: ("glass", 0x6CD8FF)}),
    "Downloads": ("""
    float tray; { float3 q = p + float3(0, .60, 0); tray = box(q, float3(.98, .34, .44), .17); ADD(blown(tray), 10) ADD(box(q - float3(.60, -.04, .44), float3(.18, .065, .05), .045), 12) }
    { float d = min(box2(p.xy - float2(0, .62), float2(.24, .40), .10), tri2(p.xy, float2(-.44, .30), float2(.44, .30), float2(0, -.20)) - .09); ADD(max(push(d, p.z, .17, .12), .012 - tray), 13) }
""", (0, -.10, 0), .60, {10: ("glass", BLUE), 12: ("ice", ICE), 13: ("lamp", WARM)}),
    "Cloud": ("""
    float a_ = puffs((p - float3(-.12, -.16, .08)) / .98) * .95; ADD(max(blown(puffs(float3((p.xy - float2(.36, .34)) / .74, (p.z + .34) / .74)) * .74), .012 - a_), 11) ADD(blown(a_), 10)
    { float2 q = p.xy - float2(-.26, -.12); float d = min(box2(q + float2(0, .10), float2(.10, .25), .06), tri2(q, float2(-.24, .06), float2(.24, .06), float2(0, .34)) - .06); ADD(push(d, p.z - .55, .09, .06), 13) }
""", (-.26, -.10, .50), .60, {10: ("glass", BLUE), 11: ("glass", VIOLET), 13: ("lamp", WARM)}),
    "Home": ("""
    float roof; { float2 q = float2(abs(p.x), p.y - .30); float2 a = float2(0, .58), b = float2(.92, -.20), d = b - a, k = q - a; float s = length(k - d * clamp(dot(k, d) / dot(d, d), 0.0, 1.0)) - .10; s = min(s, tri2(p.xy, float2(-.70, .14), float2(.70, .14), float2(0, .74))); roof = push(s, p.z, .56, .09); ADD(blown(roof), 11) }
    ADD(max(blown(box(p + float3(0, .40, 0), float3(.72, .56, .44), .10)), .012 - roof), 10) ADD(max(blown(box(p - float3(.52, .64, -.10), float3(.14, .32, .16), .06), .04), .012 - roof), 14)
    ADD(push(max(arch2(p.xy + float2(0, .94), .19, .42), -p.y - .94), p.z - .44, .06, .04), 12) ADD(push(box2(float2(abs(p.x) - .46, p.y + .28), float2(.145, .15), .05), p.z - .44, .06, .045), 13)
""", (.46, -.28, .40), .50, {10: ("glass", BLUE), 11: ("glass", VIOLET), 12: ("ice", ICE), 13: ("lamp", WARM), 14: ("glass", TEAL)}),
    "People": ("""
    float mid = bust((p - float3(0, .02, .14)) / 1.08); ADD(blown(mid), 10) ADD(max(blown(bust((p - float3(-.54, .16, -.34)) / .82) * .82), .012 - mid), 11) ADD(max(blown(bust((p - float3(.54, .16, -.34)) / .82) * .82), .012 - mid), 14)
    ADD(ball(p - float3(0, -.29, .16), .15), 13)
""", (0, -.29, .16), .65, {10: ("glass", BLUE), 11: ("glass", VIOLET), 13: ("lamp", WARM), 14: ("glass", TEAL)}),
    "Pets": ("""
    { float d = egg(p - float3(0, -.36, 0), float3(.54, .42, .27)); d = smin(d, egg(float3(abs(p.x) - .36, p.y + .60, p.z), float3(.27, .26, .23)), .16); ADD(blown(d) * .9, 10) ADD(egg(p - float3(0, -.42, .02), float3(.24, .19, .12)), 13) }
    { float3 q = float3(abs(p.x), p.y, p.z); float3 a = q - float3(.27, .52, 0); a = float3(rot(a.xy, .10), a.z); ADD(blown(egg(a, float3(.22, .32, .22)), .045), 11) a = q - float3(.76, .12, 0); a = float3(rot(a.xy, .34), a.z); ADD(blown(egg(a, float3(.20, .29, .20)), .045), 14) }
""", (0, -.42, .02), .55, {10: ("glass", BLUE), 11: ("glass", VIOLET), 13: ("lamp", WARM), 14: ("glass", TEAL)}),
    "Plants": ("""
    float rim; { float3 q = p + float3(0, .66, 0); float k = clamp(q.y + .3, 0.0, .6) / .6; rim = cyl(q - float3(0, .30, 0), .64, .12, .09); ADD(blown(rim, .045), 11) ADD(max(blown(cyl(q, .40 + .14 * k, .34, .10) * .9), .012 - rim), 10) }
    float l_ = leaf(p - float3(0, .02, .06), .90, .56, .27); ADD(l_ * .9, 14) ADD(max(leaf(p - float3(0, -.04, -.06), -.95, .50, .25), .012 - l_) * .9, 15) ADD(max(rod(p, float3(0, -.22, 0), float3(0, .06, 0), .06), .012 - min(l_, rim)), 14)
    ADD(ball(p - float3(0, -.70, 0), .17), 13)
""", (0, -.70, 0), .50, {10: ("glass", BLUE), 11: ("glass", VIOLET), 13: ("lamp", WARM), 14: ("ice", 0x35C8D8), 15: ("ice", 0x8C74FF)}),
    "Sleep": ("""
    float c_ = puffs((p - float3(.38, -.52, .34)) / .62) * .62;
    { float2 q = p.xy - float2(-.10, .10); float d = max(length(q) - .86, .72 - length(q - float2(.45, .17))); ADD(max(blown(push(d, p.z, .24, .19)), .012 - c_), 11) }
    ADD(blown(c_, .045), 10) ADD(push(star2(p.xy - float2(.50, .56), .20, .5) - .05, p.z, .11, .08), 13) ADD(push(star2(p.xy - float2(.18, .20), .11, .5) - .04, p.z, .09, .06), 13)
""", (.40, .44, 0), .60, {10: ("glass", BLUE), 11: ("glass", VIOLET), 13: ("lamp", WARM)}),
    "Calm": ("""
    { float3 q = float3(abs(p.x), p.y + .52, p.z); float a = leaf(p - float3(0, -.52, .20), 0, .56, .24), b = leaf(q - float3(.04, 0, .0), -.60, .56, .23), c = leaf(q - float3(.06, 0, -.20), -1.12, .56, .22); ADD(blown(a, .035), 14) ADD(max(blown(b, .035), .012 - a), 11) ADD(max(blown(c, .035), .012 - min(a, b)), 10) }
    ADD(ball(p - float3(0, .80, .05), .20), 13) ADD(blown(rod(p, float3(-.46, -.84, 0), float3(.46, -.84, 0), .11), .04), 11)
""", (0, .70, .05), .65, {10: ("glass", BLUE), 11: ("glass", VIOLET), 13: ("lamp", WARM), 14: ("glass", TEAL)}),
    "Sports": ("""
    float3 q = float3(rot(p.xy, .30), p.z); q = float3(q.x, rot(q.yz, .25)); float k = min(min(abs(q.x), abs(q.y)), abs(length(float2(abs(q.x) - 1.30, q.y)) - .86)); float d = length(p) - .96; ADD(blown(d + .035 * smoothstep(.055, .02, k)) * .8, k < .042 ? 12 : 10) ADD(ball(p, .30), 13)
""", (0, 0, 0), .75, {10: ("glass", BLUE), 12: ("ice", ICE), 13: ("lamp", WARM)}),
    "Work": ("""
    float body; { float3 q = p + float3(0, .16, 0); body = push(box2(q.xy, float2(1.0, .70), .20), q.z, .28, .18); ADD(blown(body), 10) float d = max(box2(q.xy, float2(.98, .68), .19), .02 - q.y - .16 * cos(q.x * 1.5) + .02); ADD(blown(push(d, q.z - .33, .055, .045), .03) * .9, 11) ADD(push(box2(q.xy - float2(0, -.12), float2(.17, .17), .07), q.z - .36, .08, .06), 13) }
    { float d = abs(box2(p.xy - float2(0, .56), float2(.32, .28), .16)) - .02; ADD(max(blown(length(float2(max(d, 0.0), p.z)) - .095, .035), .012 - body), 14) }
""", (0, -.28, .40), .55, {10: ("glass", BLUE), 11: ("glass", VIOLET), 13: ("lamp", WARM), 14: ("glass", TEAL)}),
    "Gifts": ("""
    float lid = box(p - float3(0, .10, 0), float3(.90, .18, .72), .09); ADD(max(blown(box(p + float3(0, .46, 0), float3(.78, .50, .62), .10)), .012 - lid), 10) ADD(blown(lid), 11)
    ADD(push(box2(float2(p.x, p.y + .52), float2(.13, .42), .04), p.z - .63, .05, .035), 13) ADD(push(box2(float2(p.x, p.y - .10), float2(.13, .16), .04), p.z - .73, .05, .035), 13) ADD(box(p - float3(0, .30, 0), float3(.13, .035, .70), .03), 13)
    { float3 q = float3(abs(p.x), p.y, p.z); q -= float3(.30, .54, .06); q = float3(rot(q.xy, -.95), q.z); float d = length(q.xy * float2(1.5, .9)) - .27; ADD(length(float2(abs(d) * .7, max(abs(q.z) - .08, 0.0))) - .07, 13) ADD(ball(p - float3(0, .41, .08), .14), 13) }
""", (0, .30, .40), .60, {10: ("glass", BLUE), 11: ("glass", VIOLET), 13: ("lamp", WARM)}),
    "Tasks": ("""
    float3 q = p + float3(.06, .06, 0); ADD(blown(push(box2(q.xy, float2(.80, .92), .20), q.z, .17, .13)), 10) ADD(push(box2(q.xy - float2(0, .86), float2(.30, .16), .09), q.z - .10, .19, .09), 15)
    for (int i = 0; i < 3; i++) { float y = .38 - .36 * i; ADD(rod(q, float3(-.06, y, .18), float3(i == 2 ? .08 : .46, y, .18), .056), 12) ADD(min(rod(q, float3(-.50, y, .18), float3(-.41, y - .09, .18), .052), rod(q, float3(-.41, y - .09, .18), float3(-.25, y + .11, .18), .052)), 14) }
    { float3 k = p - float3(.62, -.62, .32); ADD(disc(k, .34, .14, .10), 13) ADD(min(rod(k, float3(-.14, .01, .15), float3(-.03, -.11, .15), .052), rod(k, float3(-.03, -.11, .15), float3(.16, .12, .15), .052)), 16) }
""", (.62, -.62, .30), .60, {10: ("glass", BLUE), 12: ("ice", ICE), 13: ("lamp", WARM), 14: ("ice", 0x35C8D8), 15: ("ice", 0x8C74FF), 16: ("ink", 0x3A2A9C)}),
    "Meetings": ("""
    float body; { float3 q = p + float3(.22, 0, 0); body = push(box2(q.xy, float2(.78, .70), .24), q.z, .27, .18); ADD(blown(body), 10) float3 k = (q - float3(0, -.02, .28)); ADD(egg(k - float3(0, .20, 0), float3(.19, .19, .14)), 12) ADD(max(egg(k - float3(0, -.38, 0), float3(.36, .34, .14)), -k.y - .40), 12) ADD(egg(q - float3(.52, .44, .27), float3(.12, .12, .08)), 13) }
    { float3 q = p - float3(.80, 0, 0); ADD(max(blown(push(box2(float2(q.x, q.y / (1 + 1.2 * clamp(q.x, -.3, .3))), float2(.23, .36), .11), q.z, .21, .13), .045) * .78, .012 - body), 11) }
""", (.30, .44, .30), .50, {10: ("glass", BLUE), 11: ("glass", VIOLET), 12: ("ice", ICE), 13: ("lamp", WARM)}),
}
# What gets out through the glass is the wallpaper: the picture is thin there. DENSE says how much of the glass itself stays.
DENSE = .84


def program(text):
    """The tracer, taught to leave the picture thin where one looks through glass only."""
    def sub(a, b):
        nonlocal text
        assert text.count(a) == 1, a
        text = text.replace(a, b)
    sub("float3 inside = 1;", "float3 inside = 1; float pa = 1; bool thru = true;")
    sub("float3 e = around(r.d, u); c += f * (b == 0 ? e : min(e, 12.0)); break; }",
        "float3 e = around(r.d, u); if (b > 0 && thru) { pa = 1 - (1 - %.3f) * min(1.0, max(f.x, max(f.y, f.z))); c += pa * f * e + (1 - pa) * around(float3(0, 0, -1), u); break; } c += f * (b == 0 ? e : min(e, 12.0)); break; }" % DENSE)
    # A lamp keeps its warm color behind blue glass, which would swallow it.
    sub("c += f * m.glow * min(", "float3 f_ = f; if (all(m.col == 0) && thru && b > 0) f_ = float3(.85f * max(f.x, max(f.y, f.z))); c += f_ * m.glow * min(")
    sub("if (m.glass > 0) { float eta", "if (m.glass <= 0) thru = false; if (m.glass > 0) { float eta")
    sub("if (q.f() < F) { r = {p + n * .003, reflect(r.d, n)}; }", "if (q.f() < F) { if (b == 0) thru = false; r = {p + n * .003, reflect(r.d, n)}; }")
    sub("float4(a0, id0 >= 10 ? 1 : 0)", "float4(a0, id0 >= 10 ? pa : 0)")
    return text.replace("b < 9; b++", "b < 14; b++")


def look_of(lamp, reach, parts):
    at = lamp if isinstance(lamp, str) else "float3(%s)" % ", ".join(f"{v:.3f}" for v in lamp)
    how = {"glass": lambda c: f"clear_(0x{c:06X}, p, n, {at}, {reach}, 0x{WARM:06X})", "lamp": lambda c: f"bulb(0x{c:06X}, n)", "ice": lambda c: f"frost(0x{c:06X})", "ink": lambda c: f"ink(0x{c:06X})"}
    return " else ".join(f"if (id < {i}.5) m = {how[k](c)};" for i, (k, c) in sorted(parts.items()))
