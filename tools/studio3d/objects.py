"""Icons as small real things: thick round shapes like soft clay, each with one glossy part. x and y go from about -1 to 1, z comes toward us.
All are seen from the same place, a little from above and from the left. Ids from 10 on belong to the thing."""
OBJECTS = {}

# clay: matte with a slight sheen. gloss: the one shiny part.
import colorsys

HEAD = """
static Look clay(uint c) { Look m; m.col = lin(c); m.rough = .9; m.sheen = m.col * .30; m.coat = .22; m.coatrough = .50; return m; }
// clean warm white, its shade light lilac. satin: shiny, but it mirrors nothing sharp. lit_: more light on the side of the light, deeper on the other
static float3 to_light() { return normalize(float3(-.52, .72, .66)); }
static Look white(uint c) { Look m = clay(0xFFFCF7); m.sheen = float3(.10); m.glow = float3(.235, .225, .285); return m; }
static Look satin(uint c) { Look m; m.col = lin(c); m.coat = .7; m.coatrough = .28; return m; }
static float3 sided(float3 c, float3 n) { float k = dot(n, to_light()); return c * mix(.50, 1.0, smoothstep(-.45, .45, k)) + .10 * smoothstep(.78, 1.0, k); }
// pastel: its shade keeps the color instead of going gray. ice: the white of the night, pale blue and lit from inside
static Look chalk(uint c) { Look m = white(c); m.glow = float3(.50, .495, .54); return m; }
static Look powder(uint c) { Look m = clay(c); float3 k = lin(c); m.glow = k * (.20 + .16 * smoothstep(.10, .40, min(k.x, k.y) - k.z)); return m; }
// deep inside, its own light gathers at the edges, as in thick colored glass
static Look edged(Look m, float3 n, uint c) { float e = pow(1 - clamp(n.z, 0.0, 1.0), 1.8); m.glow += lin(c) * (.06 + 1.5 * e); return m; }
static Look ice(uint c) { Look m = clay(c); m.sheen = float3(.12); m.glow = float3(.16, .21, .36); return m; }
static Look gloss(uint c) { Look m; m.col = lin(c); m.coat = 1; m.coatrough = .05; return m; }
// night glass: dark, clear and smooth, lighter where it is thin; lit: the one part that shines by itself
static Look glass(uint c) { Look m; m.col = lin(c); m.coat = 1; m.coatrough = .03; m.sheen = m.col * 1.6 + .02; m.glow = m.col * .10; return m; }
static Look lit(uint c) { Look m; m.col = lin(c); m.coat = 1; m.coatrough = .05; m.glow = lin(c) * 1.1; return m; }
static float3 turned(float3 p) { float a = .40, b = .27; float3 q = float3(p.x, cos(b) * p.y + sin(b) * p.z, cos(b) * p.z - sin(b) * p.y); return float3(cos(a) * q.x - sin(a) * q.z, q.y, sin(a) * q.x + cos(a) * q.z); }
static float bow(float3 p, float R, float half_, float r) { float t = clamp(atan2(p.x, p.y), -half_, half_); return length(p - float3(sin(t) * R, cos(t) * R, 0)) - r; }
static float disc(float3 p, float R, float h, float e) { return push(length(p.xy) - R, p.z, h, e); }
static float tri2(float2 p, float2 a, float2 b, float2 c) { float2 e0 = b - a, e1 = c - b, e2 = a - c, v0 = p - a, v1 = p - b, v2 = p - c;
    float2 q0 = v0 - e0 * clamp(dot(v0, e0) / dot(e0, e0), 0.0, 1.0), q1 = v1 - e1 * clamp(dot(v1, e1) / dot(e1, e1), 0.0, 1.0), q2 = v2 - e2 * clamp(dot(v2, e2) / dot(e2, e2), 0.0, 1.0);
    float s = sign(e0.x * e2.y - e0.y * e2.x); float d = sqrt(min(dot(q0, q0), min(dot(q1, q1), dot(q2, q2))));
    float i = min(s * (v0.x * e0.y - v0.y * e0.x), min(s * (v1.x * e1.y - v1.y * e1.x), s * (v2.x * e2.y - v2.y * e2.x))); return i > 0 ? -d : d; }
static float star2(float2 p, float r, float k) { float2 a = float2(.809017, -.587785), b = float2(-.809017, -.587785); p.x = abs(p.x); p = p - a * (2 * max(dot(a, p), 0.0)); p = p - b * (2 * max(dot(b, p), 0.0)); p.x = abs(p.x); p.y -= r;
    float2 q = float2(-a.y, a.x) * k - float2(0, 1); float h = clamp(dot(p, q) / dot(q, q), 0.0, r); return length(p - q * h) * sign(p.y * q.x - p.x * q.y); }
static float heart2(float2 p) { p.x = abs(p.x); if (p.y + p.x > 1) return length(p - float2(.25, .75)) - .35355; float2 a = p - float2(0, 1), b = p - .5 * max(p.x + p.y, 0.0); return sqrt(min(dot(a, a), dot(b, b))) * sign(p.x - p.y); }
static float steam(float3 p, float h) { float y = clamp(p.y, -h, h); return length(float3(p.x - .07 * sin(y * 8), p.y - y, p.z)) * .85 - .055; }
static float both(float a, float b, float k) { return -smin(-a, -b, k); }
static float glint(float2 p, float R) { float2 q = abs(p); return both(R * .86 - length(q - R), max(q.x, q.y) - R, R * .42); }
static float shield(float2 p, float k) { float x = abs(p.x); return both(p.y > .15 ? x - .80 * k : length(float2(x + .55 * k, p.y - .15)) - 1.35 * k, p.y - .15 - .62 * k, .30 * k); }
static float bust(float3 q) { float b = egg(q - float3(0, -.50, 0), float3(.50, .56, .34)); return min(egg(q - float3(0, .36, 0), float3(.32, .32, .30)), max(b, -q.y - .52)); }
static float puffs(float3 q) { float d = length(float3(q.x + .52, q.y + .06, q.z)) - .36; d = smin(d, length(float3(q.x + .04, q.y - .20, q.z)) - .50, .10); d = smin(d, length(float3(q.x - .54, q.y + .03, q.z)) - .40, .10); return smin(d, box(float3(q.x, q.y + .22, q.z), float3(.86, .20, .30), .19), .08); }
static float leaf(float3 q, float a, float L, float wide) { q = float3(rot(q.xy, a), q.z); float2 k = float2(abs(q.x) + (L * L - wide * wide) / (2 * wide), q.y - L); float R = (L * L + wide * wide) / (2 * wide); return push(length(k) - R + .03, q.z, .09, .08); }
static float hoop(float3 p, float R, float r) { return length(float2(length(p.xy) - R, p.z)) - r; }
// round below and above, thin below: a pin
static float pin(float3 p, float r1, float r2, float h) { float b = (r1 - r2) / h, a = sqrt(1 - b * b); float2 q = float2(length(p.xz), p.y); float k = dot(q, float2(-b, a));
    return k < 0 ? length(q) - r1 : (k > a * h ? length(q - float2(0, h)) - r2 : dot(q, float2(a, b)) - r1); }
static float2 map(float3 w, constant float *u, bool clear) { float2 h = float2(1e9, 0);
#define ADD(d, i) { float k_ = (d); if (k_ < h.x) h = float2(k_, i); }
    if (U(51) > 0) { ADD(w.z + U(52), 1) if (clear) return h; }
    float3 p = turned(w);
"""
MID = "return h; }\nstatic Look look(float id, float3 w, float3 n, constant float *u) { Look m; float3 p = turned(w); (void) p; if (id < 2) { m.col = .8; return m; }\n"
TAIL = "return m; }\n"


def thing(name, shape, parts):
    """parts: number of the part: ("clay" or "gloss", color), or (kind, upper color, lower color, from this height, to this height)"""
    OBJECTS[name] = (shape, parts)


def tint(c, world):
    """The same color in another world."""
    h, l, s = colorsys.rgb_to_hls(*[(c >> k & 255) / 255 for k in (16, 8, 0)])
    if world == "pastel":                                          # powder: light and soft, but still clean colors
        gold = max(0.0, 1 - abs(h - .122) / .03) * (s > .6)       # yellow: toward lemon, away from mustard
        q = colorsys.hls_to_rgb(h + .016 * gold, .64 + .24 * l + .015 * gold, min(1, s * .95 + .05 * gold))
        q = [v * k + w * (1 - k) for v, w, k in zip(q, (1.0, .90, .82), [.95 + .05 * gold] * 3)]
    else:                                                          # night glass: jewels. orange and yellow stay amber, dark they would be brown
        warm = max(0.0, 1 - abs(h - .105) / .075)
        q = colorsys.hls_to_rgb(h, .09 + .27 * l + .12 * warm, min(1, s * .95 + .10))
    return sum(round(v * 255) << k for v, k in zip(q, (16, 8, 0)))


def pale(k, q):
    return k in ("clay", "gloss") and min(q[0] >> s & 255 for s in (16, 8, 0)) >= 0xD0 and q[0] not in SKY


SKY = (0xD3E4FF,)                                                  # light, but not white: the cloud


# In powder two colors can come too close to each other. These parts have one of their own there.
OWN = {("clay", 0x92CEFF): 0xE3DAFF, ("gloss", 0xFFC9A0): 0xFFB6C6}


def look_of(parts, world=""):
    c = []
    first = parts
    bright = {i: q[0] for i, (k, *q) in parts.items()}
    whites = {i: ("ice", 0xBFD0FF) if world == "night" else ("chalk" if world else "white", 0xFFFCF7) for i, (k, *q) in parts.items() if pale(k, q)}
    if world:
        night = world == "night"
        parts = {i: (("glass*" if k.startswith("clay") else "lit") if night else k if k.startswith("clay") else "powder", *[tint(v, world) if isinstance(v, int) and v > 255 and not (night and not k.startswith("clay")) else v for v in q]) for i, (k, *q) in parts.items()}
        if not night:
            parts = {i: ("powder" if k.startswith("clay") else k, *q) for i, (k, *q) in parts.items()}
    own = {i: ('powder', OWN[k, q[0]]) for i, (k, *q) in first.items() if world == 'pastel' and (k, q[0]) in OWN}
    parts = {**parts, **whites, **own}
    for i, (kind, *q) in sorted(parts.items()):
        if kind.endswith("*"):
            c.append(f"if (id < {i}.5) m = edged({kind[:-1]}(0x{q[0]:06X}), n, 0x{bright[i]:06X});")
            continue
        if kind.endswith("+"):                                     # stands off by brightness too
            c.append(f"if (id < {i}.5) {{ m = {kind[:-1]}(0x{q[0]:06X}); m.col = sided(m.col, n); }}")
            continue
        c.append(f"if (id < {i}.5) m = {kind}(0x{q[0]:06X});" if len(q) == 1 else
                 f"if (id < {i}.5) {{ m = {kind}(0x{q[0]:06X}); Look o_ = {kind}(0x{q[1]:06X}); float k_ = smoothstep({q[2]:.3f}, {q[3]:.3f}, p.y); m.col = mix(m.col, o_.col, k_); m.sheen = mix(m.sheen, o_.sheen, k_); }}")
    return " else ".join(c)


thing("Phone", """
    float3 q = float3((p.x - p.y) * .7071, -(p.x + p.y) * .7071 - .10, p.z);
    { float3 c = q - float3(0, -.74, 0); float t = clamp(atan2(c.x, c.y), -.80, .80), k = abs(t) / .80; ADD((length(c - float3(sin(t) * 1.02, cos(t) * 1.02, 0)) - .195 - .135 * k * k * (3 - 2 * k)) * .85, 10) }
    ADD(cyl(float3(abs(q.x) - .74, q.y + .345, q.z), .235, .10, .06), 11)
    { float3 a = float3((p.x - p.y) * .7071, (p.x + p.y) * .7071 + .02, p.z); ADD(bow(a, .56, .50, .085), 12) ADD(bow(a, .90, .58, .085), 12) }
""", {10: ("clay", 0x1FC776), 11: ("clay", 0x0E8560), 12: ("gloss", 0xFFC21A)})

thing("Messages", """
    { float3 q = p - float3(.24, .30, -.26); float d = box2(q.xy, float2(.74, .50), .30); d = smin(d, tri2(q.xy, float2(.30, -.35), float2(.62, -.35), float2(.66, -.70)) - .05, .10); ADD(push(d, q.z, .17, .13), 11) }
    { float3 q = p - float3(-.20, -.16, .16); float d = box2(q.xy, float2(.80, .54), .32); d = smin(d, tri2(q.xy, float2(-.58, -.38), float2(-.18, -.38), float2(-.60, -.80)) - .05, .10); ADD(push(d, q.z, .19, .15), 10)
      float x = q.x - .42 * clamp(round(q.x / .42), -1.0, 1.0); ADD(egg(float3(x, q.y, q.z - .19), float3(.135, .135, .10)), q.x > .21 ? 13 : 12) }
""", {10: ("clay", 0x2F66F6), 11: ("clay", 0x62CCF8), 12: ("clay", 0xF6F8FF), 13: ("gloss", 0xFFC21A)})

thing("Camera", """
    float d = box2(p.xy + float2(0, .10), float2(1.0, .66), .26); ADD(push(d, p.z, .30, .17), 10)
    ADD(push(box2(p.xy - float2(0, .56), float2(.40, .22), .14), p.z, .22, .12), 11)
    ADD(push(box2(p.xy - float2(-.70, .58), float2(.15, .10), .07), p.z, .13, .07), 12)
    { float3 q = p - float3(0, -.12, .30); ADD(disc(q, .55, .13, .10), 13) ADD(disc(q - float3(0, 0, .09), .41, .10, .06), 11) ADD(egg(q - float3(0, 0, .15), float3(.31, .31, .17)), 14) }
    ADD(egg(p - float3(.74, .30, .29), float3(.11, .11, .07)), 13)
""", {10: ("clay+", 0xFF9226), 11: ("clay+", 0x8A3A20), 12: ("clay", 0xF2495C), 13: ("clay", 0xFFF3E2), 14: ("gloss", 0x1FA8EE)})

thing("Music", """
    float2 l = float2(-.42, -.56), r = float2(.56, -.36);
    float a = rod(p, float3(-.17, -.52, 0), float3(-.17, .58, 0), .125), b = rod(p, float3(.81, -.32, 0), float3(.81, .80, 0), .125);
    float3 q = p - float3(.32, .62, 0); q.y -= .225 * q.x; float beam = box(q, float3(.615, .215, .17), .12) * .95;
    ADD(smin(min(a, b), beam, .06), 10)
    for (int i = 0; i < 2; i++) { float2 c = i ? r : l; float3 k = p - float3(c.x + .02, c.y - .06, .02); k = float3(rot(k.xy, .35), k.z); ADD(egg(k, float3(.38, .29, .25)), 11) }
""", {10: ("clay+", 0xA545FA), 11: ("gloss+", 0xFF66BC)})

thing("Maps", """
    { float x = p.x; float t = abs(fract((x + .96) / 1.28) - .5) * 2; float zz = (t - .5) * .44; float3 q = float3(x, p.y + .20 - (t - .5) * .10, p.z + .14 - zz);
      float dd = push(box2(q.xy, float2(.98, .70), .12), q.z, .105, .085) * .80; float seg = x < -.32 ? 10 : (x < .32 ? 11 : 10); ADD(dd, seg)
      float road = abs(q.y + .16 + .20 * sin(x * 3.2 + .6)) - .075; ADD(max(push(road * .8, q.z - .085, .045, .03), box2(q.xy, float2(.93, .65), .1)) * .80, 12) }
    { float3 q = p - float3(.22, .42, .42); ADD(pin(q + float3(0, .86, 0), .05, .41, .86), 13) ADD(egg(q - float3(0, .01, .37), float3(.19, .19, .10)), 12) }
""", {10: ("clay", 0x2CCB78), 11: ("clay", 0x2A93EE), 12: ("clay", 0xFFF8EC), 13: ("gloss", 0xF2304A)})

thing("Weather", """
    { float3 q = p - float3(.34, .34, -.22); ADD(length(q) - .43, 11) float a = atan2(q.y, q.x), k = 6.28319 / 9; a = a - k * round(a / k); float r = length(q.xy); float3 c = float3(r * cos(a), r * sin(a), q.z + .30); ADD(rod(c, float3(.60, 0, 0), float3(.73, 0, 0), .085), 12) }
    { float3 q = p - float3(-.12, -.34, .16); float z = q.z * 1.15; float d = length(float3(q.x + .52, q.y + .06, z)) - .36; d = smin(d, length(float3(q.x + .04, q.y - .20, z)) - .50, .10); d = smin(d, length(float3(q.x - .54, q.y + .03, z)) - .40, .10);
      d = smin(d, box(float3(q.x, q.y + .22, z), float3(.86, .20, .30), .19), .08); ADD(d * .87, 10) }
""", {10: ("clay", 0xD3E4FF, 0x6E9BEA, .02, -.62), 11: ("satin", 0xFFB612), 12: ("clay", 0xFF8A1E)})

thing("Clock", """
    float3 q = p - float3(0, -.08, 0);
    ADD(disc(q, .84, .27, .17), 10) ADD(disc(q - float3(0, 0, .20), .64, .10, .04), 11)
    { float3 b = float3(abs(q.x), q.y, q.z); float3 c = b - float3(.53, .70, 0); c = float3(rot(c.xy, -.64), c.z); float bell = max(length(float3(c.x, c.y * 1.1, c.z)) - .33, -c.y - .03); ADD(smin(bell, bell + .02, .05) - .035, 12)
      ADD(rod(b, float3(.50, -.76, 0), float3(.66, -.96, 0), .12), 12) }
    ADD(rod(q, float3(0, 0, .335), float3(0, .42, .335), .062), 13) ADD(rod(q, float3(0, 0, .335), float3(.30, .17, .335), .062), 13)
    ADD(egg(q - float3(0, 0, .36), float3(.12, .12, .09)), 14)
""", {10: ("clay", 0x6250F2), 11: ("clay", 0xFFF8EE), 12: ("clay", 0xFFB02A), 13: ("clay", 0x231C5E), 14: ("gloss", 0xF8304E)})

thing("Photos", """
    { float3 q = p - float3(.16, .12, -.26); q = float3(rot(q.xy, -.20), q.z); ADD(push(box2(q.xy, float2(.78, .76), .18), q.z, .12, .09), 14) }
    { float3 q = p - float3(-.08, -.10, .08); float f = box2(q.xy, float2(.86, .82), .22); ADD(push(f, q.z, .16, .12), 10) float in_ = box2(q.xy - float2(0, .02), float2(.68, .62), .12); ADD(push(in_, q.z - .13, .05, .02), 11)
      float m1 = tri2(q.xy, float2(-.62, -.52), float2(-.20, .16), float2(.26, -.52)) - .06, m2 = tri2(q.xy, float2(-.10, -.52), float2(.30, -.06), float2(.62, -.52)) - .06; ADD(max(push(m1, q.z - .18, .09, .06), in_), 12) ADD(max(push(m2, q.z - .22, .10, .06), in_), 13)
      ADD(length(q - float3(.32, .33, .22)) - .175, 15) }
""", {10: ("clay", 0xF4E6D3, 0xE2C9AE, .6, -.8), 11: ("clay", 0x58BEFA), 12: ("clay", 0x1E9E72), 13: ("clay", 0x46D488), 14: ("clay", 0xF4589A), 15: ("gloss", 0xFFBC14)})


thing("Mail", """
    ADD(push(box2(p.xy + float2(0, .08), float2(1.0, .70), .24), p.z, .19, .15), 10)
    { float d = tri2(p.xy + float2(0, .08), float2(-.80, .56), float2(.80, .56), float2(0, -.10)) - .11; ADD(push(d, p.z - .19, .085, .07), 11) }
    ADD(ball(p - float3(.84, .62, .20), .25), 12)
""", {10: ("clay", 0xF0402F), 11: ("clay", 0xFF8566), 12: ("gloss", 0xFFC21A)})

thing("Calendar", """
    float3 q = p + float3(0, .07, 0); float d = box2(q.xy, float2(.90, .88), .26);
    if (q.y > .30) { ADD(push(d, q.z, .235, .16), 11) } else ADD(push(d, q.z, .20, .15), 10)
    ADD(rod(float3(abs(q.x) - .44, q.y, q.z), float3(0, .74, .12), float3(0, 1.0, .12), .10), 12)
    { float2 c = float2(clamp(round(q.x / .40), -1.0, 1.0), clamp(round((q.y + .30) / .38), -1.0, 1.0)); bool big = c.x > .5 && c.y < .5 && c.y > -.5; if (!big) ADD(egg(q - float3(c.x * .40, c.y * .38 - .30, .20), float3(.095, .095, .07)), 13) ADD(egg(q - float3(.42, -.32, .21), float3(.21, .21, .15)), 14) }
""", {10: ("clay", 0xF6EBDD, 0xE0CDB8, .3, -.9), 11: ("clay", 0xF23A50), 12: ("clay", 0x34306E), 13: ("clay", 0x8FA0D8), 14: ("gloss", 0xF23A50)})

thing("Video", """
    { float3 q = p + float3(0, .30, 0); ADD(push(box2(q.xy, float2(.98, .60), .20), q.z, .20, .14), 10) ADD(push(tri2(q.xy, float2(-.17, .25), float2(-.17, -.25), float2(.27, 0)) - .10, q.z - .20, .11, .08), 11) }
    { float3 q = p - float3(-.92, .36, 0); q = float3(rot(q.xy, .24), q.z) - float3(.95, .17, 0); float s = fract((q.x - .55 * q.y) / .54 + .12); ADD(push(box2(q.xy, float2(.97, .175), .10), q.z, .20, .09), s < .5 ? 12 : 13) }
""", {10: ("clay", 0xF0356E), 11: ("gloss", 0xFFC21A), 12: ("clay", 0x5646B4), 13: ("clay", 0xFFF1DE)})

thing("Browser", """
    { float3 q = p; float n = noise(q * 1.55 + float3(3.2, 1.1, 5.4)) + .4 * noise(q * 4.1); ADD(length(q) - .90, n > .10 ? 11 : 10) }
    { float3 q = float3(rot(p.xy, .36), p.z); q = float3(q.x, rot(q.yz, -.52)); float r = length(q.xz) - 1.13; float d = length(float2(max(abs(r) - .06, 0.0), q.y)) - .085; ADD(d * .95, 12) }
""", {10: ("clay", 0x2C86F4), 11: ("clay", 0x3FD98C), 12: ("gloss", 0xFF8A1E)})

thing("Files", """
    { float3 q = p - float3(0, .06, -.20); float d = min(box2(q.xy + float2(0, .10), float2(.92, .66), .18), box2(q.xy - float2(-.48, .52), float2(.44, .28), .16)); ADD(push(d, q.z, .11, .09), 11) }
    { float3 q = p - float3(.04, .22, .02); q = float3(rot(q.xy, .06), q.z); ADD(push(box2(q.xy, float2(.74, .56), .12), q.z, .07, .05), 12) ADD(rod(q, float3(-.44, .34, .08), float3(.10, .34, .08), .055), 13) }
    { float3 q = p - float3(0, -.30, .22); q = float3(q.x * (1 - .05 * q.y), rot(q.yz, -.10)); ADD(push(box2(q.xy, float2(1.0, .52), .20), q.z, .13, .11) * .93, 10) ADD(push(box2(q.xy + float2(0, .04), float2(.30, .085), .08), q.z - .13, .06, .05) * .93, 13) }
""", {10: ("clay", 0xFFB81F), 11: ("clay", 0xEE7A12), 12: ("clay", 0xFFF1DE), 13: ("gloss", 0x2C6BF2)})

thing("Settings", """
    { float a = atan2(p.x, p.y), k = 6.28319 / 8; a -= k * round(a / k); float r = length(p.xy); float2 q = float2(r * sin(a), r * cos(a)); float d = smin(r - .74, box2(q - float2(0, .80), float2(.185 - .10 * (q.y - .8), .20), .09), .10); ADD(push(d * .95, p.z, .23, .14), 10) }
    ADD(disc(p - float3(0, 0, .19), .50, .12, .08), 11) ADD(egg(p - float3(0, 0, .28), float3(.29, .29, .19)), 12)
""", {10: ("clay", 0x7C8DC4), 11: ("clay", 0x343C7C), 12: ("gloss", 0x22B9F4)})

thing("Store", """
    { float3 q = p + float3(0, .28, 0); q.x *= 1 + .16 * q.y; float d = box2(q.xy, float2(.93, .70), .20); ADD(push(d, q.z, .30, .16) * .88, q.y < -.36 ? 11 : 10) ADD(push(star2(q.xy, .33, .50) - .07, q.z - .30, .10, .07) * .88, 12) }
    { float3 q = p - float3(0, .50, 0); float d = q.y > 0 ? hoop(q, .37, .10) : length(float2(abs(q.x) - .37, q.z)) - .10; ADD(max(d, -q.y - .3), 11) }
""", {10: ("clay", 0x17C79C), 11: ("clay", 0x0C8378), 12: ("gloss", 0xFFC21A)})

thing("Notes", """
    { float3 q = p - float3(-.02, -.12, -.20); ADD(push(box2(q.xy, float2(.84, .84), .20), q.z, .09, .07), 11) }
    { float3 q = p - float3(-.08, .02, .02); ADD(push(box2(q.xy, float2(.84, .86), .20), q.z, .13, .10), 10) for (int i = 0; i < 3; i++) ADD(rod(q, float3(-.52, .44 - .34 * i, .13), float3(i == 0 ? .50 : (i == 1 ? .12 : -.08), .44 - .34 * i, .13), .062), 12) }
    { float3 a = float3(.90, .66, .34), b = float3(.34, -.42, .34), n = normalize(b - a); float t = dot(p - a, n), r = length(p - a - n * t); float L = length(b - a);
      ADD(max(push(r - .155, t - L * .5, L * .5, .03), -t + .0), 13) ADD(egg(p - a + n * .02, float3(.16, .16, .16)), 14) float c = max((r - .155 + (t - L) * .46) * .90, max(L - .02 - t, t - L - .30)); ADD(c, t > L + .19 ? 12 : 15) }
""", {10: ("clay", 0xFFC928), 11: ("clay", 0xF09412), 12: ("clay", 0x8A4A1C), 13: ("gloss", 0xF23A50), 14: ("clay", 0xFF8FA0), 15: ("clay", 0xFFE3BE)})

thing("Calculator", """
    ADD(push(box2(p.xy, float2(.78, 1.0), .24), p.z, .22, .16), 10)
    ADD(push(box2(p.xy - float2(0, .64), float2(.58, .21), .10), p.z - .22, .06, .05), 11)
    { float2 c = float2(clamp(round(p.x / .40), -1.0, 1.0), clamp(round((p.y + .24) / .37), -1.0, 1.0)); float3 q = p - float3(c.x * .40, c.y * .37 - .24, .23);
      if (c.x > .5 && c.y < .5) { float3 w = p - float3(.40, -.425, .23); ADD(push(box2(w.xy, float2(.155, .325), .11), w.z, .09, .07), 13) } else ADD(push(box2(q.xy, float2(.155, .14), .10), q.z, .09, .07), c.x > .5 ? 13 : 12) }
""", {10: ("clay", 0x5C6BD0), 11: ("gloss", 0x5FF0B4), 12: ("clay", 0xF4F1FF), 13: ("clay", 0xFF8420)})

thing("Games", """
    { float3 q = float3(abs(p.x), p.y, p.z); float d = box2(q.xy - float2(0, .14), float2(.80, .44), .36); float2 g = rot(q.xy - float2(.74, -.32), .26); d = smin(d, box2(g, float2(.23, .42), .22), .26); ADD(push(d, q.z, .25, .19) * .95, 10) ADD(box(q - float3(.50, .56, -.04), float3(.21, .16, .15), .11), 11) }
    { float2 q = abs(p.xy - float2(-.48, .16)); ADD(push(min(box2(q, float2(.25, .088), .05), box2(q, float2(.088, .25), .05)), p.z - .25, .085, .06), 12) }
    { float3 q = p - float3(.48, .16, .27); float2 c = abs(q.x) > abs(q.y) ? float2(sign(q.x), 0) : float2(0, sign(q.y)); ADD(egg(q - float3(c * .20, 0), float3(.105, .105, .09)), c.x > .5 ? 14 : (c.y > .5 ? 13 : (c.y < -.5 ? 12 : 15))) }
""", {10: ("clay", 0x7C46F2), 11: ("clay", 0x6A3CE2), 12: ("clay", 0xF6F1FF), 13: ("gloss", 0xFFC21A), 14: ("gloss", 0xFF4F6C), 15: ("gloss", 0x3FE0A0)})


thing("Health", """
    ADD(push(heart2(float2(p.x, p.y + .98) / 1.72) * 1.72, p.z, .32, .28) * .95, 10)
    { float2 k[6] = {float2(-.62, .02), float2(-.30, .02), float2(-.13, .30), float2(.10, -.30), float2(.26, .02), float2(.62, .02)}; for (int i = 0; i < 5; i++) ADD(rod(p, float3(k[i], .33), float3(k[i + 1], .33), .062), 11) }
""", {10: ("gloss", 0xF5304E), 11: ("clay", 0xFFF1E4)})

thing("Contacts", """
    float d = box2(p.xy, float2(.80, .95), .22); ADD(push(d, p.z, .22, .15), p.x < -.48 ? 11 : 10)
    { float y = p.y - .52 * clamp(round(p.y / .52), -1.0, 1.0); ADD(box(float3(p.x - .84, y, p.z), float3(.14, .18, .12), .08), p.y > .26 ? 13 : (p.y < -.26 ? 15 : 14)) }
    { float3 q = p - float3(.16, 0, .24); ADD(egg(q - float3(0, .30, 0), float3(.24, .24, .17)), 12) float3 k = q - float3(0, -.46, 0); ADD(max(egg(k, float3(.42, .42, .17)), -k.y - .02) , 12) }
""", {10: ("clay", 0x27A5F2), 11: ("clay", 0x1A5CC0), 12: ("clay", 0xFFF1E4), 13: ("gloss", 0xFF4F6C), 14: ("gloss", 0xFFC21A), 15: ("gloss", 0x33D392)})

thing("Wallet", """
    { float3 q = p - float3(-.10, .34, .02); q = float3(rot(q.xy, .12), q.z); ADD(push(box2(q.xy, float2(.70, .46), .12), q.z + .10, .055, .04), 12) q = p - float3(.04, .24, .08); q = float3(rot(q.xy, .05), q.z); ADD(push(box2(q.xy, float2(.74, .46), .12), q.z, .055, .04), 13) }
    { float3 q = p + float3(0, .20, 0); ADD(push(box2(q.xy, float2(1.0, .66), .22), q.z - .20, .13, .12), 10) ADD(push(box2(q.xy - float2(0, .02), float2(.98, .66), .22), q.z + .20, .13, .12), 10) ADD(push(box2(q.xy + float2(0, .30), float2(1.0, .36), .22), q.z, .30, .2), 10)
      ADD(push(box2(q.xy - float2(.78, .04), float2(.34, .19), .17), q.z - .33, .09, .08), 11) ADD(egg(q - float3(.64, .04, .42), float3(.105, .105, .08)), 14) }
""", {10: ("clay", 0xA8582C), 11: ("clay", 0x6A2F1C), 12: ("clay", 0x2FCB83), 13: ("clay", 0xF8506C), 14: ("gloss", 0xFFC21A)})

thing("Bank", """
    ADD(box(p + float3(0, .80, 0), float3(1.0, .15, .40), .10), 10) ADD(box(p + float3(0, .58, 0), float3(.88, .10, .33), .07), 11)
    { float x = p.x - .46 * clamp(round((p.x + .23) / .46), -1.0, 2.0) + .23; ADD(cyl(float3(x, p.y + .12, p.z - .10), .125, .42, .05), 12) }
    ADD(push(tri2(p.xy, float2(-.86, .36), float2(.86, .36), float2(0, .88)) - .12, p.z, .38, .11), 10)
    ADD(egg(p - float3(0, .56, .38), float3(.17, .17, .11)), 13)
""", {10: ("clay", 0x3E5CF2), 11: ("clay", 0x3452E4), 12: ("clay", 0xF6ECDF, 0xDCCBC2, .3, -.6), 13: ("gloss", 0xFFC21A)})

thing("Shopping", """
    { float3 q = p - float3(.20, .04, 0); q.x *= 1 - .22 * q.y; ADD(push(box2(q.xy, float2(.70, .36), .14), q.z, .32, .13) * .85, 10) float x = q.x - .34 * clamp(round(q.x / .34), -1.0, 1.0); ADD(rod(float3(x, q.y, q.z), float3(0, .15, .33), float3(0, -.15, .33), .06) * .85, 11) }
    { float3 q = p - float3(.02, .52, -.02); q = float3(rot(q.xy, -.10), q.z); ADD(box(q, float3(.25, .34, .20), .07), 13) q = p - float3(.50, .56, .04); q = float3(rot(q.xy, .12), q.z); ADD(box(q, float3(.23, .40, .18), .07), 14) }
    { float d = rod(p, float3(-.98, .68, 0), float3(-.72, .68, 0), .085); d = min(d, rod(p, float3(-.72, .68, 0), float3(-.40, -.54, 0), .085)); d = min(d, rod(p, float3(-.40, -.54, 0), float3(.72, -.54, 0), .085)); ADD(d, 12) }
    { float x = abs(p.x - .16) - .44; float3 q = float3(x, p.y + .80, p.z - .10); ADD(disc(q, .19, .12, .07), 12) ADD(egg(q - float3(0, 0, .12), float3(.09, .09, .06)), 14) }
""", {10: ("clay", 0xFB5A2E), 11: ("clay", 0xFFF1E4), 12: ("clay", 0x5866C6), 13: ("clay", 0x2CCB86), 14: ("gloss", 0xFFC21A)})

thing("Food", """
    { float3 q = p - float3(0, .20, 0); float d = egg(q, float3(.96, .66, .86)); float k = -q.y; ADD(-smin(-d, -k, .16) , 10) }
    for (int i = 0; i < 6; i++) { float a[6] = {-.95, -.30, .38, -.62, .05, .85}, b[6] = {.62, .72, .62, 1.05, 1.12, 1.0}; float3 n = float3(sin(a[i]) * cos(b[i]), sin(b[i]), cos(a[i]) * cos(b[i])); ADD(egg(p - float3(0, .20, 0) - n * float3(.95, .65, .85), float3(.075, .055, .06)), 11) }
    { float3 q = p - float3(0, .10, 0); float t = atan2(q.x, q.z); float3 k = float3(q.x, q.y + .045 * sin(9 * t), q.z); ADD(cyl(k, .99, .065, .06) * .75, 12) }
    { float3 q = p + float3(0, .06, 0); float2 z = rot(q.xz, .785); float dr = max(0.0, abs(z.x) + abs(z.y) - 1.05); ADD(box(float3(z.x, q.y + dr * .45, z.y), float3(.76, .035, .76), .03) * .75, 13) }
    ADD(cyl(p + float3(0, .25, 0), .93, .15, .11), 14)
    ADD(cyl(p + float3(0, .60, 0), .92, .20, .17), 10)
""", {10: ("clay", 0xF59A35), 11: ("clay", 0xFFEBC4), 12: ("clay", 0x47C94E), 13: ("gloss", 0xFFC21A), 14: ("clay", 0x7A3418)})

thing("Flights", """
    float3 q = float3(rot(p.xy, .70 * -1), p.z); float v_ = abs(q.x);
    ADD(egg(q, float3(.25, 1.12, .26)), q.y > .74 ? 12 : 10)
    ADD(push(box2(float2(v_ - .46, q.y + .62 * v_ - .20), float2(.50, .22), .12), q.z, .10, .08) * .80, 11)
    ADD(push(box2(float2(v_ - .20, q.y + .55 * v_ + .74), float2(.28, .14), .09), q.z, .08, .06) * .80, 11)
    ADD(box(float3(q.x, q.y + .84 , q.z - .22), float3(.05, .16, .20), .045), 12)
    ADD(rod(float3(v_, q.y, q.z), float3(.48, .06, .12), float3(.48, -.16, .12), .105), 12)
""", {10: ("clay", 0xE4ECFF, 0xB4C8F6, .5, -.7), 11: ("clay", 0x2F74F4), 12: ("gloss", 0xFF6A2A)})

thing("Car", """
    { float3 q = p - float3(0, .32, -.10); q.x *= 1 + .26 * q.y; ADD(push(box2(q.xy, float2(.72, .44), .22), q.z, .42, .18) * .88, 10) ADD(push(box2(q.xy - float2(0, .02), float2(.55, .27), .13), q.z - .42, .05, .04) * .88, 13) }
    ADD(box(p - float3(0, -.24, .06), float3(1.0, .38, .52), .24), 10)
    ADD(box(p - float3(0, -.48, .12), float3(.98, .13, .52), .12), 11)
    { float3 q = float3(abs(p.x) - .66, p.y + .16, p.z - .56); ADD(egg(q, float3(.18, .18, .11)), 14) ADD(box(float3(abs(p.x) - .68, p.y + .74, p.z - .06), float3(.18, .24, .32), .11), 12) }
    ADD(box(p - float3(0, -.18, .58), float3(.27, .075, .06), .055), 12) ADD(box(float3(abs(p.x) - .92, p.y - .20, p.z - .18), float3(.14, .11, .11), .085), 11) ADD(rod(float3(abs(p.x), p.y, p.z), float3(.66, .10, .14), float3(.90, .19, .18), .055), 11)
""", {10: ("clay", 0xF2384C), 11: ("clay", 0xB01A3C), 12: ("clay", 0x5450A8), 13: ("gloss", 0x7AD4FF), 14: ("gloss", 0xFFC928)})

thing("Train", """
    { float3 q = p - float3(0, .12, 0); ADD(push(box2(q.xy, float2(.76, .86), .34), q.z, .40, .20), q.y < -.30 ? 11 : 10) ADD(push(box2(q.xy - float2(0, .14), float2(.58, .30), .13), q.z - .40, .06, .05), 13) ADD(box(q - float3(0, .64, .40), float3(.27, .075, .06), .055), 12)
      ADD(egg(float3(abs(q.x) - .46, q.y + .54, q.z - .41), float3(.135, .135, .09)), 14) ADD(box(q - float3(0, -.54, .41), float3(.17, .055, .05), .045), 15) }
    { float3 q = float3(abs(p.x), p.y, p.z); ADD(rod(q, float3(.44, -.76, .12), float3(.70, -.98, .12), .085), 12) ADD(rod(p, float3(-.50, -.84, .12), float3(.50, -.84, .12), .07), 12) }
""", {10: ("clay", 0x14B8A6), 11: ("clay", 0x0B7F80), 12: ("clay", 0x4A68B0), 13: ("gloss", 0x9FE6FF), 14: ("gloss", 0xFFC21A), 15: ("clay", 0xFFF1E4)})

thing("Fitness", """
    float3 q = float3(rot(p.xy, .62), p.z); q = float3(rot(q.xz, -.35).x, q.y, rot(q.xz, -.35).y); float v_ = abs(q.x);
    ADD(rod(q, float3(-.95, 0, 0), float3(.95, 0, 0), .105), 11)
    ADD(cyl(float3(q.y, v_ - .56, q.z), .52, .155, .10), 10) ADD(cyl(float3(q.y, v_ - .83, q.z), .38, .125, .08), 12)
""", {10: ("gloss", 0xFF6F1F), 11: ("clay", 0xA9B8E8), 12: ("clay", 0x5866C6)})


thing("News", """
    ADD(box(p - float3(.74, -.16, -.10), float3(.26, .74, .11), .10), 11)
    { float3 q = p - float3(-.10, 0, .04); ADD(push(box2(q.xy, float2(.80, .95), .16), q.z, .15, .11), 10) ADD(push(box2(q.xy - float2(0, .62), float2(.60, .15), .08), q.z - .15, .07, .05), 12) ADD(push(box2(q.xy - float2(-.33, .10), float2(.27, .24), .08), q.z - .15, .06, .05), 13)
      for (int i = 0; i < 4; i++) { float y = .24 - .27 * i; ADD(rod(q, float3(i < 2 ? .16 : -.54, y, .15), float3(i == 3 ? .20 : .54, y, .15), .052), 14) } }
""", {10: ("clay", 0xF6EBDD, 0xDCC9B6, .4, -.9), 11: ("clay", 0x5C74C0), 12: ("gloss", 0xF23A50), 13: ("clay", 0xFFC21A), 14: ("clay", 0x8290CC)})

thing("Books", """
    { float3 q = p - float3(-.66, 0, 0); ADD(box(q, float3(.29, .98, .34), .10), abs(q.y + .66) < .09 ? 13 : 10) ADD(box(q - float3(0, .45, .34), float3(.14, .24, .05), .045), 14) }
    { float3 q = p - float3(-.08, -.11, .03); ADD(box(q, float3(.27, .87, .34), .10), abs(q.y - .55) < .08 ? 14 : 11) ADD(egg(q - float3(0, -.28, .34), float3(.13, .13, .08)), 13) }
    { float3 q = p - float3(.60, -.03, 0); q = float3(rot(q.xy, -.20), q.z); ADD(box(q, float3(.25, .92, .32), .10), 12) ADD(box(q - float3(0, .52, .32), float3(.13, .06, .05), .045), 14) ADD(box(q - float3(0, -.56, .32), float3(.13, .06, .05), .045), 14) }
""", {10: ("clay", 0x7A48F0), 11: ("clay", 0xFF6A3A), 12: ("clay", 0x14B58C), 13: ("gloss", 0xFFC21A), 14: ("clay", 0xFFF1E4)})

thing("Recorder", """
    ADD(rod(p, float3(0, .60, 0), float3(0, .12, 0), .37), 10) for (int i = 0; i < 3; i++) ADD(rod(p, float3(-.15, .62 - .22 * i, .36), float3(.08, .62 - .22 * i, .36), .045), 13)
    { float3 q = p - float3(0, .10, 0); float d = q.y < 0 ? hoop(q, .62, .09) : length(float3(abs(q.x) - .62, max(q.y - .12, 0.0), q.z)) - .09; ADD(d, 11) ADD(rod(q, float3(0, -.62, 0), float3(0, -.92, 0), .09), 11) ADD(box(q - float3(0, -.98, 0), float3(.46, .10, .28), .09), 11) }
    ADD(ball(p - float3(.66, .76, .10), .20), 12)
""", {10: ("clay", 0xF5355A), 11: ("clay", 0x5E6DCB), 12: ("gloss", 0xFFC21A), 13: ("clay", 0xFFF1E4)})

thing("Podcasts", """
    { float3 q = p - float3(0, .05, 0); float d = q.y > 0 ? hoop(q, .82, .115) : length(float3(abs(q.x) - .82, min(q.y + .20, 0.0), q.z)) - .115; ADD(d, 11) }
    ADD(box(float3(abs(p.x) - .80, p.y + .46, p.z - .02), float3(.24, .42, .32), .19), 10)
    ADD(disc(p - float3(0, -.34, .04), .36, .14, .10), 12) ADD(push(tri2(p.xy + float2(0, .34), float2(-.08, .13), float2(-.08, -.13), float2(.14, 0)) - .04, p.z - .18, .06, .04), 13)
""", {10: ("clay", 0x9A52FA), 11: ("clay", 0x7C48EE), 12: ("gloss", 0xFFC21A), 13: ("clay", 0x7C48EE)})

thing("Radio", """
    float3 q = p + float3(0, .22, 0); ADD(push(box2(q.xy, float2(1.0, .66), .24), q.z, .29, .18), 10)
    ADD(disc(q - float3(-.42, 0, .29), .42, .06, .05), 11) for (int i = 0; i < 7; i++) { float a = i * 1.0472; float2 c = i == 6 ? float2(0) : .23 * float2(cos(a), sin(a)); ADD(egg(q - float3(-.42 + c.x, c.y, .35), float3(.06, .06, .045)), 13) }
    ADD(push(box2(q.xy - float2(.48, .24), float2(.32, .17), .09), q.z - .29, .06, .05), 13) ADD(rod(q, float3(.52, .30, .36), float3(.52, .18, .36), .035), 12) ADD(disc(float3(abs(q.x - .48) - .19, q.y + .26, q.z - .30), .135, .10, .06), 11)
    ADD(rod(p, float3(-.44, .42, -.10), float3(.62, .86, -.10), .055), 11) ADD(ball(p - float3(.66, .88, -.10), .13), 12)
""", {10: ("clay", 0xF29A4A), 11: ("clay", 0x7A3418), 12: ("gloss", 0xF23A50), 13: ("clay", 0xFFF1E4)})

thing("TV", """
    float3 q = p + float3(0, .14, 0); ADD(push(box2(q.xy, float2(1.0, .70), .26), q.z, .28, .18), 10) ADD(push(box2(q.xy - float2(-.17, 0), float2(.68, .52), .18), q.z - .28, .05, .04), 11)
    { float a = length(q.xy - float2(.12, .18)) - .15; ADD(egg(q - float3(.12, .20, .33), float3(.15, .15, .08)), 13) (void) a; float d = max(length(q.xy - float2(-.55, -.62)) - .50, box2(q.xy - float2(-.17, 0), float2(.64, .48), .15)); d = min(d, max(length(q.xy - float2(.20, -.78)) - .55, box2(q.xy - float2(-.17, 0), float2(.64, .48), .15))); ADD(push(d, q.z - .32, .05, .035), 12) }
    for (int i = 0; i < 3; i++) ADD(egg(q - float3(.77, .28 - .28 * i, .29), float3(.10, .10, .08)), i == 0 ? 14 : 15)
    { float x = abs(p.x); ADD(rod(float3(x, p.y, p.z), float3(.04, .54, 0), float3(.34, .92, 0), .075), 15) ADD(rod(float3(x, p.y, p.z), float3(.52, -.80, .05), float3(.64, -.98, .05), .09), 15) }
""", {10: ("clay", 0x5866C6), 11: ("gloss", 0x74D0FF), 12: ("clay", 0x34CC7C), 13: ("clay", 0xFFC21A), 14: ("clay", 0xF5355A), 15: ("clay", 0x7C8DD0)})

thing("Translate", """
    { float3 q = p - float3(.38, -.24, -.18); float d = box2(q.xy, float2(.60, .54), .20); d = smin(d, tri2(q.xy, float2(.14, -.40), float2(.46, -.40), float2(.46, -.72)) - .05, .10); ADD(push(d, q.z, .17, .13), 11)
      float k = rod(q, float3(-.14, .14, .18), float3(.36, .14, .18), .048); k = min(k, rod(q, float3(.11, .28, .18), float3(.11, .20, .18), .048)); k = min(k, rod(q, float3(.22, .12, .18), float3(-.10, -.30, .18), .048)); k = min(k, rod(q, float3(.02, .02, .18), float3(.34, -.30, .18), .048)); ADD(k, 12) }
    { float3 q = p - float3(-.32, .28, .16); float d = box2(q.xy, float2(.64, .60), .22); d = smin(d, tri2(q.xy, float2(-.46, -.44), float2(-.10, -.44), float2(-.46, -.80)) - .05, .10); ADD(push(d, q.z, .19, .15), 10)
      float3 s = float3(abs(q.x), q.y, q.z); ADD(min(rod(s, float3(0, .32, .21), float3(.25, -.30, .21), .075), rod(s, float3(0, -.08, .21), float3(.15, -.08, .21), .065)), 13) }
""", {10: ("clay", 0x2F66F6), 11: ("clay", 0xFF7434), 12: ("clay", 0xFFF1E4), 13: ("clay", 0xFFF1E4)})

thing("School", """
    { float3 q = p - float3(0, .30, 0); q = float3(q.x, rot(q.yz, .38)); float2 k = rot(q.xz, .785); ADD(box(float3(k.x, q.y, k.y), float3(.74, .085, .74), .07), 10) ADD(egg(q - float3(0, .10, 0), float3(.11, .07, .11)), 12) }
    { float3 q = p - float3(0, -.22, -.06); ADD(cyl(q, .56, .40, .16), 11) }
    { float d = rod(p, float3(0, .42, .04), float3(.72, .18, .44), .045); d = min(d, rod(p, float3(.72, .18, .44), float3(.72, -.24, .44), .045)); ADD(d, 12) float3 q = p - float3(.72, -.44, .44); ADD(cyl(q, .10 + .05 * clamp(-q.y * 4, -1.0, 1.0), .20, .05) * .8, 12) }
""", {10: ("clay", 0x3E5CF2), 11: ("clay", 0x3452E4), 12: ("gloss", 0xFFC21A)})

thing("Drawing", """
    { float d = length(p.xy * float2(.92, 1.06)) - .88; d = -smin(-d, length(p.xy - float2(.34, -.78)) - .25, .16); d = max(d, .13 - length(p.xy - float2(.42, -.26))); ADD(push(d, p.z, .14, .11) * .9, 10) }
    ADD(egg(p - float3(-.52, .16, .14), float3(.19, .19, .13)), 11) ADD(egg(p - float3(-.16, .52, .14), float3(.19, .19, .13)), 12) ADD(egg(p - float3(-.46, -.34, .14), float3(.19, .19, .13)), 13) ADD(egg(p - float3(.30, .50, .14), float3(.17, .17, .12)), 14)
    { float3 a = float3(.96, .90, .42), b = float3(.10, -.36, .36); float3 n = normalize(b - a); float s = dot(p - a, n), r = length(p - a - n * s); float L = length(b - a); float k = s < L * .62 ? .075 : (s < L * .80 ? .10 : .10 * sqrt(max(0.0, 1 - (s - L * .80) / (L * .24)))); ADD(max(r - k, max(-s, s - L * 1.03)) * .7, s < L * .62 ? 15 : (s < L * .78 ? 16 : 11)) }
""", {10: ("clay", 0xF6C68A), 11: ("gloss", 0xF5355A), 12: ("gloss", 0xFFC21A), 13: ("gloss", 0x2F7CF6), 14: ("gloss", 0x2CCB86), 15: ("clay", 0x8A4A1C), 16: ("clay", 0xC4CEF2)})

thing("Recipes", """
    { float3 q = p + float3(0, .50, 0); ADD(cyl(q, .78, .40, .20), 10) ADD(rod(float3(abs(q.x), q.y, q.z), float3(.74, .22, 0), float3(.98, .22, 0), .10), 11) }
    { float3 q = p + float3(0, .06, 0); float d = max(egg(q, float3(.80, .28, .80)), -q.y - .02); ADD(min(cyl(q, .84, .07, .06), d), 11) ADD(egg(q - float3(0, .33, 0), float3(.16, .13, .16)), 12) }
    ADD(steam(p - float3(-.40, .64, 0), .20), 13) ADD(steam(p - float3(0, .76, 0), .22), 13) ADD(steam(p - float3(.40, .64, 0), .20), 13)
""", {10: ("clay", 0xF5404A), 11: ("clay", 0xB01A3C), 12: ("gloss", 0xFFC21A), 13: ("clay", 0x9DB6EE)})

thing("Coffee", """
    { float3 q = p - float3(-.10, -.18, 0); float k = clamp((q.y + .5) / 1.0, 0.0, 1.0); float d = cyl(q, .48 + .16 * sqrt(k), .52, .16) * .85; d = max(d, -cyl(q - float3(0, .52, 0), .54, .16, .04)); ADD(d, 10) ADD(cyl(q - float3(0, .30, 0), .56, .06, .02), 11)
      ADD(max(hoop(q - float3(.66, .06, 0), .24, .085), -q.x + .54), 10) ADD(push(heart2(float2(q.x, q.y + .22) / .42) * .42, abs(q.z) - .62, .07, .05) * .9, 12) }
    ADD(cyl(p + float3(.04, .80, 0), .94, .075, .07), 13)
    ADD(steam(p - float3(-.32, .72, 0), .20), 14) ADD(steam(p - float3(.10, .76, 0), .20), 14)
""", {10: ("clay", 0xF2E8F4, 0xB9B4E0, .2, -.7), 11: ("clay", 0x8A4A24), 12: ("gloss", 0x18B98A), 13: ("clay", 0x7C8DD0), 14: ("clay", 0x9DB6EE)})

thing("Tickets", """
    { float3 q = p - float3(.10, .26, -.16); q = float3(rot(q.xy, -.24), q.z); float d = max(box2(q.xy, float2(.92, .48), .14), .17 - length(float2(abs(q.x) - .94, q.y))); ADD(push(d, q.z, .11, .08), 11) }
    { float3 q = p - float3(-.04, -.18, .12); q = float3(rot(q.xy, .16), q.z); float d = max(box2(q.xy, float2(.96, .50), .14), .17 - length(float2(abs(q.x) - .98, q.y))); ADD(push(d, q.z, .13, .10), 10) ADD(push(star2(q.xy - float2(-.20, 0), .24, .50) - .06, q.z - .13, .08, .06), 12)
      float y = q.y - .22 * clamp(round(q.y / .22), -1.0, 1.0); ADD(egg(float3(q.x - .46, y, q.z - .13), float3(.05, .07, .05)), 13) }
""", {10: ("clay", 0xFF7A26), 11: ("clay", 0x8246F4), 12: ("gloss", 0xFFE04A), 13: ("clay", 0xFFF1E4)})

thing("Flashlight", """
    float3 q = float3(rot(p.xy, -.72), p.z); q.y += .06; float R = length(q.xz);
    ADD(cyl(q + float3(0, .56, 0), .235, .48, .10), q.y < -.82 ? 11 : 10)
    { float k = clamp((q.y + .10) / .34, 0.0, 1.0); float d = push(R - mix(.235, .43, k), q.y - .09, .22, .05); ADD(d * .80, 11) ADD(cyl(q - float3(0, .32, 0), .45, .08, .06), 13) }
    ADD(egg(q - float3(0, .36, 0), float3(.39, .20, .39)), 12) { float3 k = float3(abs(q.x), q.y, q.z); ADD(rod(k, float3(0, .76, 0), float3(0, 1.0, 0), .08), 12) ADD(rod(k, float3(.42, .64, 0), float3(.58, .83, 0), .08), 12) }
    ADD(egg(q - float3(0, -.38, .23), float3(.09, .14, .08)), 14)
""", {10: ("clay", 0xFFB01E), 11: ("clay", 0x5866C6), 12: ("gloss", 0xFFD42E), 13: ("clay", 0xC4CEF2), 14: ("clay", 0xF5355A)})

thing("Compass", """
    float3 q = p + float3(0, .10, 0); ADD(disc(q, .88, .22, .16), 10) ADD(disc(q - float3(0, 0, .17), .68, .08, .04), 11)
    ADD(rod(p, float3(0, .78, 0), float3(0, .88, 0), .13), 10) ADD(hoop(p - float3(0, .98, 0), .13, .05), 10)
    { float a = atan2(q.x, q.y); a -= 1.5708 * round(a / 1.5708); float r = length(q.xy); ADD(rod(float3(r * sin(a), r * cos(a), q.z), float3(0, .52, .25), float3(0, .58, .25), .045), 12) }
    { float2 k = rot(q.xy, .62); float d = tri2(float2(k.x, abs(k.y)), float2(-.13, 0), float2(.13, 0), float2(0, .46)) - .035; ADD(push(d, q.z - .29, .055, .04), k.y > 0 ? 13 : 12) } ADD(egg(q - float3(0, 0, .35), float3(.09, .09, .06)), 10)
""", {10: ("clay", 0xF2A21E), 11: ("clay", 0xFFF1E4), 12: ("clay", 0x34408C), 13: ("gloss", 0xF5304E)})

thing("Scanner", """
    ADD(push(box2(p.xy, float2(.56, .80), .13), p.z, .13, .10), 10) for (int i = 0; i < 4; i++) { float y = .52 - .24 * i - (i > 1 ? .26 : 0); ADD(rod(p, float3(-.32, y, .13), float3(i == 3 ? .06 : .32, y, .13), .05), 12) }
    { float2 q = abs(p.xy) - .66; if (q.y > q.x) q = q.yx; float d = q.y > 0 ? length(float2(length(q) - .24, p.z)) : length(float3(q.x - .24, max(-q.y - .16, 0.0), p.z)); ADD(d - .095, 11) }
    ADD(rod(p, float3(-.96, -.02, .20), float3(.96, -.02, .20), .09), 13)
""", {10: ("clay", 0xF6EBDD, 0xDCC9B6, .4, -.8), 11: ("clay", 0x2C8CF6), 12: ("clay", 0x8290CC), 13: ("gloss", 0x2EE29A)})

thing("Passwords", """
    { float3 q = p + float3(0, .34, 0); ADD(push(box2(q.xy, float2(.80, .62), .24), q.z, .31, .20), 10) ADD(disc(q - float3(0, .10, .31), .17, .05, .04), 12) ADD(push(box2(q.xy + float2(0, .14), float2(.075, .20), .06), q.z - .31, .05, .04), 12) }
    { float3 q = p - float3(0, .40, 0); float d = q.y > 0 ? hoop(q, .46, .125) : length(float2(abs(q.x) - .46, q.z)) - .125; ADD(max(d, -q.y - .3), 11) }
""", {10: ("gloss", 0xFFB81F), 11: ("clay", 0x5866B4), 12: ("clay", 0x6A2F1C)})

thing("Security", """
    float2 q = p.xy - float2(0, .14); ADD(push(shield(q, 1.05), p.z, .19, .14) * .95, 10) ADD(push(shield(q - float2(0, .02), .78), p.z - .19, .09, .07) * .95, 11)
    ADD(min(rod(p, float3(-.30, .08, .30), float3(-.07, -.17, .30), .085), rod(p, float3(-.07, -.17, .30), float3(.34, .34, .30), .085)), 12)
""", {10: ("clay", 0x0E8A62), 11: ("gloss", 0x2CD48C), 12: ("clay", 0xFFF1E4)})

thing("Assistant", """
    ADD(push(glint(p.xy - float2(-.20, -.10), .82), p.z, .20, .15) * .8, 10) ADD(push(glint(p.xy - float2(.64, .66), .33), p.z - .08, .13, .09) * .8, 11) ADD(push(glint(p.xy - float2(.66, -.58), .36), p.z - .10, .13, .09) * .8, 12)
""", {10: ("gloss", 0x8A48F6), 11: ("clay", 0xFFBE1E), 12: ("clay", 0x2C96F6)})

thing("Search", """
    float3 q = p - float3(-.22, .22, 0); ADD(hoop(q, .60, .15), 10) ADD(egg(q, float3(.58, .58, .15)), 11)
    { float2 n = float2(.7071, -.7071); ADD(rod(p, float3(-.22 + n.x * .74, .22 + n.y * .74, 0), float3(-.22 + n.x * .86, .22 + n.y * .86, 0), .125), 12) ADD(rod(p, float3(-.22 + n.x * 1.06, .22 + n.y * 1.06, 0), float3(-.22 + n.x * 1.42, .22 + n.y * 1.42, 0), .17), 13) }
""", {10: ("clay", 0x2F66F6), 11: ("gloss", 0x9ADCFF), 12: ("clay", 0xFFC21A), 13: ("clay", 0x5866C6)})

thing("Downloads", """
    { float3 q = p + float3(0, .60, 0); ADD(box(q, float3(.98, .34, .44), .17), 11) ADD(box(q - float3(.62, -.04, .44), float3(.17, .065, .05), .045), 12) }
    { float d = min(box2(p.xy - float2(0, .62), float2(.24, .40), .10), tri2(p.xy, float2(-.44, .30), float2(.44, .30), float2(0, -.24)) - .09); ADD(push(d, p.z - .22, .17, .12), 10) }
""", {10: ("gloss", 0x12C49A), 11: ("clay", 0x5E6DCB), 12: ("clay", 0xFFC21A)})

thing("Cloud", """
    ADD(puffs(float3((p.xy - float2(.36, .34)) / .74, (p.z + .34) / .74)) * .74, 11) ADD(puffs((p - float3(-.12, -.16, .08)) / .98) * .95, 10)
    { float2 q = p.xy - float2(-.30, -.10); float d = min(box2(q + float2(0, .10), float2(.095, .24), .06), tri2(q, float2(-.22, .06), float2(.22, .06), float2(0, .32)) - .06); ADD(push(d, p.z - .54, .10, .06), 12) }
""", {10: ("clay", 0x3E8EFA), 11: ("clay", 0x92CEFF), 12: ("clay", 0xFFF1E4)})

thing("Home", """
    ADD(box(p + float3(0, .40, 0), float3(.72, .56, .44), .10), 10) ADD(box(p - float3(.52, .60, -.10), float3(.13, .32, .15), .06), 12)
    { float2 q = float2(abs(p.x), p.y - .30); float2 a = float2(0, .58), b = float2(.92, -.20), d = b - a, k = q - a; float s = length(k - d * clamp(dot(k, d) / dot(d, d), 0.0, 1.0)) - .10; s = min(s, tri2(p.xy, float2(-.70, .14), float2(.70, .14), float2(0, .74))); ADD(push(s, p.z, .56, .09), 11) }
    ADD(push(max(arch2(p.xy + float2(0, .94), .19, .42), -p.y - .94), p.z - .44, .06, .04), 13) ADD(push(box2(float2(abs(p.x) - .46, p.y + .28), float2(.135, .14), .05), p.z - .44, .06, .045), 14)
""", {10: ("clay", 0xFFE2BC), 11: ("clay", 0xF5483E), 12: ("clay", 0xB4283A), 13: ("clay", 0x4A2C6E), 14: ("gloss", 0xFFC21A)})

thing("People", """
    ADD(bust((p - float3(-.54, .16, -.34)) / .82) * .82, 11) ADD(bust((p - float3(.54, .16, -.34)) / .82) * .82, 12) ADD(bust((p - float3(0, .02, .14)) / 1.08), 10)
""", {10: ("gloss", 0x2F74F6), 11: ("clay", 0xFF8534), 12: ("clay", 0x2CCB86)})

thing("Pets", """
    { float d = egg(p - float3(0, -.36, 0), float3(.54, .42, .27)); d = smin(d, egg(float3(abs(p.x) - .36, p.y + .60, p.z), float3(.27, .26, .23)), .16); ADD(d * .9, 10) ADD(egg(p - float3(0, -.42, .20), float3(.32, .25, .12)), 11) }
    { float3 q = float3(abs(p.x), p.y, p.z); float3 a = q - float3(.27, .52, 0); a = float3(rot(a.xy, .10), a.z); ADD(egg(a, float3(.22, .32, .22)), 10) a = q - float3(.76, .12, 0); a = float3(rot(a.xy, .34), a.z); ADD(egg(a, float3(.20, .29, .20)), 10) }
""", {10: ("clay", 0xFF7F2E), 11: ("gloss", 0xFFC9A0)})

thing("Plants", """
    { float3 q = p + float3(0, .66, 0); float k = clamp(q.y + .3, 0.0, .6) / .6; ADD(cyl(q, .40 + .14 * k, .34, .10) * .9, 10) ADD(cyl(q - float3(0, .30, 0), .64, .12, .09), 11) }
    ADD(rod(p, float3(0, -.40, 0), float3(0, .06, 0), .065), 12) ADD(leaf(p - float3(.0, .02, .05), .90, .56, .27), 13) ADD(leaf(p - float3(0, -.04, -.02), -.95, .50, .25), 12)
""", {10: ("clay", 0xF0683A), 11: ("clay", 0xFF8A58), 12: ("clay", 0x0E9A5E), 13: ("gloss", 0x34D67E)})

thing("Sleep", """
    { float2 q = p.xy - float2(-.10, .10); float d = max(length(q) - .86, .72 - length(q - float2(.45, .17))); ADD(push(d, p.z, .24, .19), 10) }
    ADD(puffs((p - float3(.38, -.52, .30)) / .62) * .62, 11) ADD(push(star2(p.xy - float2(.50, .56), .17, .5) - .05, p.z, .11, .08), 12) ADD(push(star2(p.xy - float2(.20, .20), .10, .5) - .04, p.z, .09, .06), 12)
""", {10: ("gloss", 0xFFC21A), 11: ("clay", 0xD3E4FF, 0x6E9BEA, -.40, -.92), 12: ("clay", 0x6C5CF6)})

thing("Calm", """
    { float3 q = float3(abs(p.x), p.y + .52, p.z); ADD(leaf(q - float3(.06, 0, -.16), -1.12, .56, .22), 11) ADD(leaf(q - float3(.04, 0, .0), -.60, .56, .23), 12) ADD(leaf(p - float3(0, -.52, .17), 0, .56, .24), 13) }
    ADD(ball(p - float3(0, .80, .05), .20), 14) ADD(rod(p, float3(-.46, -.82, 0), float3(.46, -.82, 0), .10), 10)
""", {10: ("clay", 0x9C3FEA), 11: ("clay", 0x9C3FEA), 12: ("clay", 0xFF66AE), 13: ("clay", 0xFFD0E4), 14: ("gloss", 0xFFC21A)})

thing("Sports", """
    float3 q = float3(rot(p.xy, .30), p.z); q = float3(q.x, rot(q.yz, .25)); float k = min(min(abs(q.x), abs(q.y)), abs(length(float2(abs(q.x) - 1.30, q.y)) - .86)); ADD((length(p) - .96 + .035 * smoothstep(.055, .02, k)) * .8, k < .042 ? 11 : 10)
""", {10: ("gloss", 0xFF7A26), 11: ("clay", 0x6A2814)})

thing("Work", """
    { float3 q = p + float3(0, .16, 0); ADD(push(box2(q.xy, float2(1.0, .70), .20), q.z, .27, .17), 11) float d = max(box2(q.xy, float2(1.02, .72), .21), .02 - q.y - .16 * cos(q.x * 1.5) + .02); ADD(push(d, q.z, .32, .10) * .9, 10) ADD(push(box2(q.xy - float2(0, -.10), float2(.17, .17), .07), q.z - .32, .08, .06), 12) }
    { float d = abs(box2(p.xy - float2(0, .56), float2(.32, .28), .16)) - .02; ADD(length(float2(max(d, 0.0), p.z)) - .085, 10) }
""", {10: ("clay", 0x9E5230), 11: ("clay", 0xB8662E), 12: ("gloss", 0xFFC21A)})

thing("Gifts", """
    ADD(box(p + float3(0, .46, 0), float3(.78, .50, .62), .10), abs(p.x) < .17 || abs(p.z) < .15 ? 12 : 10) ADD(box(p - float3(0, .10, 0), float3(.90, .18, .72), .09), abs(p.x) < .17 || abs(p.z) < .15 ? 12 : 11)
    { float3 q = float3(abs(p.x), p.y, p.z); q -= float3(.30, .50, .06); q = float3(rot(q.xy, -.95), q.z); float d = length(q.xy * float2(1.5, .9)) - .27; ADD(length(float2(abs(d) * .7, max(abs(q.z) - .08, 0.0))) - .07, 12) ADD(ball(p - float3(0, .37, .08), .14), 12) }
""", {10: ("clay", 0xF5355A), 11: ("clay", 0xD81E50), 12: ("gloss", 0xFFC21A)})

thing("Tasks", """
    float3 q = p + float3(.06, .06, 0); ADD(push(box2(q.xy, float2(.80, .92), .20), q.z, .15, .12), 10) ADD(push(box2(q.xy + float2(0, .06), float2(.62, .74), .10), q.z - .15, .05, .04), 11) ADD(push(box2(q.xy - float2(0, .86), float2(.30, .16), .09), q.z - .10, .17, .09), 12)
    for (int i = 0; i < 3; i++) { float y = .38 - .36 * i; ADD(rod(q, float3(-.04, y, .20), float3(i == 2 ? .10 : .40, y, .20), .052), 13) ADD(min(rod(q, float3(-.44, y, .20), float3(-.36, y - .08, .20), .045), rod(q, float3(-.36, y - .08, .20), float3(-.22, y + .10, .20), .045)), 14) }
    { float3 k = p - float3(.62, -.62, .30); ADD(disc(k, .34, .14, .10), 15) ADD(min(rod(k, float3(-.14, .01, .15), float3(-.03, -.11, .15), .05), rod(k, float3(-.03, -.11, .15), float3(.16, .12, .15), .05)), 11) }
""", {10: ("clay", 0x3E5CF2), 11: ("clay", 0xFFF1E4), 12: ("clay", 0x3452E4), 13: ("clay", 0x8290CC), 14: ("clay", 0x18B97C), 15: ("gloss", 0x22CB82)})

thing("Meetings", """
    { float3 q = p + float3(.22, 0, 0); ADD(push(box2(q.xy, float2(.78, .70), .24), q.z, .25, .17), 10) float3 k = (q - float3(0, -.02, .26)); ADD(egg(k - float3(0, .20, 0), float3(.19, .19, .14)), 12) ADD(max(egg(k - float3(0, -.38, 0), float3(.36, .34, .14)), -k.y - .40), 12) ADD(egg(q - float3(.54, .46, .25), float3(.10, .10, .07)), 13) }
    { float3 q = p - float3(.80, 0, 0); ADD(push(box2(float2(q.x, q.y / (1 + 1.2 * clamp(q.x, -.3, .3))), float2(.23, .36), .11), q.z, .20, .12) * .78, 11) }
""", {10: ("clay", 0x12B5C4), 11: ("clay", 0x0B7288), 12: ("clay", 0xFFF1E4), 13: ("gloss", 0xF5304E)})

thing("Travel", """
    { float3 q = p + float3(0, .10, 0); ADD(push(box2(q.xy, float2(.78, .70), .24), q.z, .28, .17), 10) float x = q.x - .40 * clamp(round(q.x / .40), -1.0, 1.0); ADD(rod(float3(x, q.y, q.z), float3(0, -.42, .27), float3(0, .42, .27), .065), 11) }
    ADD(rod(float3(abs(p.x), p.y, p.z), float3(.30, .55, -.04), float3(.30, 1.02, -.04), .06), 13) ADD(rod(p, float3(-.30, 1.04, -.04), float3(.30, 1.04, -.04), .085), 13)
    { float3 q = float3(abs(p.x) - .46, p.y + .88, p.z - .06); ADD(disc(q, .20, .13, .06), 13) ADD(disc(q - float3(0, 0, .12), .085, .05, .03), 14) }
    ADD(disc(p - float3(.40, -.30, .34), .21, .07, .05), 12)
""", {10: ("clay", 0x18B9C6), 11: ("clay", 0x0F93A6), 12: ("gloss", 0xFFC21A), 13: ("clay", 0x5C6BD0), 14: ("clay", 0xF4F1FF)})
