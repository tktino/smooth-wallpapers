"""Icons as small real things: thick round shapes like soft clay, each with one glossy part. x and y go from about -1 to 1, z comes toward us.
All are seen from the same place, a little from above and from the left. Ids from 10 on belong to the thing."""
OBJECTS = {}

# clay: matte with a slight sheen. gloss: the one shiny part.
HEAD = """
static Look clay(uint c) { Look m; m.col = lin(c); m.rough = .9; m.sheen = m.col * .30; m.coat = .22; m.coatrough = .50; return m; }
static Look gloss(uint c) { Look m; m.col = lin(c); m.coat = 1; m.coatrough = .05; return m; }
static float3 turned(float3 p) { float a = .40, b = .27; float3 q = float3(p.x, cos(b) * p.y + sin(b) * p.z, cos(b) * p.z - sin(b) * p.y); return float3(cos(a) * q.x - sin(a) * q.z, q.y, sin(a) * q.x + cos(a) * q.z); }
static float bow(float3 p, float R, float half_, float r) { float t = clamp(atan2(p.x, p.y), -half_, half_); return length(p - float3(sin(t) * R, cos(t) * R, 0)) - r; }
static float disc(float3 p, float R, float h, float e) { return push(length(p.xy) - R, p.z, h, e); }
static float tri2(float2 p, float2 a, float2 b, float2 c) { float2 e0 = b - a, e1 = c - b, e2 = a - c, v0 = p - a, v1 = p - b, v2 = p - c;
    float2 q0 = v0 - e0 * clamp(dot(v0, e0) / dot(e0, e0), 0.0, 1.0), q1 = v1 - e1 * clamp(dot(v1, e1) / dot(e1, e1), 0.0, 1.0), q2 = v2 - e2 * clamp(dot(v2, e2) / dot(e2, e2), 0.0, 1.0);
    float s = sign(e0.x * e2.y - e0.y * e2.x); float d = sqrt(min(dot(q0, q0), min(dot(q1, q1), dot(q2, q2))));
    float i = min(s * (v0.x * e0.y - v0.y * e0.x), min(s * (v1.x * e1.y - v1.y * e1.x), s * (v2.x * e2.y - v2.y * e2.x))); return i > 0 ? -d : d; }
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


def thing(name, shape, look):
    OBJECTS[name] = (shape, look)


thing("Phone", """
    float3 q = float3((p.x - p.y) * .7071, -(p.x + p.y) * .7071 - .10, p.z);
    float body = bow(q - float3(0, -.74, 0), 1.02, .72, .20);
    float3 e = float3(abs(q.x) - .70, q.y + .16, q.z); float ends = box(e, float3(.28, .28, .29), .21);
    ADD(smin(body, ends, .16), 10)
    ADD(box(float3(abs(q.x) - .70, q.y + .42, q.z), float3(.235, .10, .25), .09), 11)
    { float3 a = float3((p.x - p.y) * .7071, (p.x + p.y) * .7071 + .02, p.z); ADD(bow(a, .56, .50, .085), 12) ADD(bow(a, .90, .58, .085), 12) }
""", "if (id < 10.5) m = clay(0x1FC776); else if (id < 11.5) m = clay(0x0E8560); else m = gloss(0xFFC21A);")

thing("Messages", """
    { float3 q = p - float3(.24, .30, -.26); float d = box2(q.xy, float2(.74, .50), .30); d = smin(d, tri2(q.xy, float2(.30, -.35), float2(.62, -.35), float2(.66, -.70)) - .05, .10); ADD(push(d, q.z, .17, .13), 11) }
    { float3 q = p - float3(-.20, -.16, .16); float d = box2(q.xy, float2(.80, .54), .32); d = smin(d, tri2(q.xy, float2(-.58, -.38), float2(-.18, -.38), float2(-.60, -.80)) - .05, .10); ADD(push(d, q.z, .19, .15), 10)
      float x = q.x - .42 * clamp(round(q.x / .42), -1.0, 1.0); ADD(egg(float3(x, q.y, q.z - .19), float3(.135, .135, .10)), q.x > .21 ? 13 : 12) }
""", "if (id < 10.5) m = clay(0x2F66F6); else if (id < 11.5) m = clay(0x62CCF8); else if (id < 12.5) m = clay(0xF6F8FF); else m = gloss(0xFFC21A);")

thing("Camera", """
    float d = box2(p.xy + float2(0, .10), float2(1.0, .66), .26); ADD(push(d, p.z, .30, .17), 10)
    ADD(push(box2(p.xy - float2(0, .56), float2(.40, .22), .14), p.z, .22, .12), 11)
    ADD(push(box2(p.xy - float2(-.70, .58), float2(.15, .10), .07), p.z, .13, .07), 12)
    { float3 q = p - float3(0, -.12, .30); ADD(disc(q, .55, .13, .10), 13) ADD(disc(q - float3(0, 0, .09), .41, .10, .06), 11) ADD(egg(q - float3(0, 0, .15), float3(.31, .31, .17)), 14) }
    ADD(egg(p - float3(.74, .30, .29), float3(.11, .11, .07)), 13)
""", "if (id < 10.5) m = clay(0xFB8A22); else if (id < 11.5) m = clay(0x8A3A20); else if (id < 12.5) m = clay(0xF2495C); else if (id < 13.5) m = clay(0xFFF3E2); else m = gloss(0x1FA8EE);")

thing("Music", """
    float2 l = float2(-.42, -.56), r = float2(.56, -.36);
    float a = rod(p, float3(-.17, -.52, 0), float3(-.17, .58, 0), .125), b = rod(p, float3(.81, -.32, 0), float3(.81, .80, 0), .125);
    float3 q = p - float3(.32, .62, 0); q.y -= .225 * q.x; float beam = box(q, float3(.615, .215, .17), .12) * .95;
    ADD(smin(min(a, b), beam, .06), 10)
    for (int i = 0; i < 2; i++) { float2 c = i ? r : l; float3 k = p - float3(c.x + .02, c.y - .06, .02); k = float3(rot(k.xy, .35), k.z); ADD(egg(k, float3(.38, .29, .25)), 11) }
""", "if (id < 10.5) m = clay(0x9A35F0); else m = gloss(0xFF5AB4);")

thing("Maps", """
    { float x = p.x; float t = abs(fract((x + .96) / 1.28) - .5) * 2; float zz = (t - .5) * .44; float3 q = float3(x, p.y + .20 - (t - .5) * .10, p.z + .14 - zz);
      float dd = push(box2(q.xy, float2(.98, .70), .12), q.z, .105, .085) * .80; float seg = x < -.32 ? 10 : (x < .32 ? 11 : 10); ADD(dd, seg)
      float road = abs(q.y + .16 + .20 * sin(x * 3.2 + .6)) - .075; ADD(max(push(road * .8, q.z - .085, .045, .03), box2(q.xy, float2(.93, .65), .1)) * .80, 12) }
    { float3 q = p - float3(.22, .42, .42); ADD(pin(q + float3(0, .86, 0), .05, .41, .86), 13) ADD(egg(q - float3(0, .01, .37), float3(.19, .19, .10)), 12) }
""", "if (id < 10.5) m = clay(0x2CCB78); else if (id < 11.5) m = clay(0x2A93EE); else if (id < 12.5) m = clay(0xFFF8EC); else m = gloss(0xF2304A);")

thing("Weather", """
    { float3 q = p - float3(.34, .34, -.22); ADD(length(q) - .43, 11) float a = atan2(q.y, q.x), k = 6.28319 / 9; a = a - k * round(a / k); float r = length(q.xy); float3 c = float3(r * cos(a), r * sin(a), q.z); ADD(rod(c, float3(.60, 0, 0), float3(.73, 0, 0), .085), 12) }
    { float3 q = p - float3(-.12, -.34, .16); float z = q.z * 1.15; float d = length(float3(q.x + .52, q.y + .06, z)) - .36; d = smin(d, length(float3(q.x + .04, q.y - .20, z)) - .50, .10); d = smin(d, length(float3(q.x - .54, q.y + .03, z)) - .40, .10);
      d = smin(d, box(float3(q.x, q.y + .22, z), float3(.86, .20, .30), .19), .08); ADD(d * .87, 10) }
""", "if (id < 10.5) m = clay(0xDCEBFF); else if (id < 11.5) m = gloss(0xFFB612); else m = clay(0xFF8A1E);")

thing("Clock", """
    float3 q = p - float3(0, -.08, 0);
    ADD(disc(q, .84, .27, .17), 10) ADD(disc(q - float3(0, 0, .20), .64, .10, .04), 11)
    { float3 b = float3(abs(q.x), q.y, q.z); float3 c = b - float3(.53, .70, 0); c = float3(rot(c.xy, -.64), c.z); float bell = max(length(float3(c.x, c.y * 1.1, c.z)) - .33, -c.y - .03); ADD(smin(bell, bell + .02, .05) - .035, 12)
      ADD(rod(b, float3(.50, -.76, 0), float3(.66, -.96, 0), .12), 12) }
    ADD(rod(q, float3(0, 0, .335), float3(0, .42, .335), .062), 13) ADD(rod(q, float3(0, 0, .335), float3(.30, .17, .335), .062), 13)
    ADD(egg(q - float3(0, 0, .36), float3(.12, .12, .09)), 14)
""", "if (id < 10.5) m = clay(0x6250F2); else if (id < 11.5) m = clay(0xFFF8EE); else if (id < 12.5) m = clay(0xFFB02A); else if (id < 13.5) m = clay(0x231C5E); else m = gloss(0xF8304E);")

thing("Photos", """
    { float3 q = p - float3(.16, .12, -.26); q = float3(rot(q.xy, -.20), q.z); ADD(push(box2(q.xy, float2(.78, .76), .18), q.z, .12, .09), 14) }
    { float3 q = p - float3(-.08, -.10, .08); float f = box2(q.xy, float2(.86, .82), .22); ADD(push(f, q.z, .16, .12), 10) float in_ = box2(q.xy - float2(0, .02), float2(.68, .62), .12); ADD(push(in_, q.z - .13, .05, .02), 11)
      float m1 = tri2(q.xy, float2(-.62, -.52), float2(-.20, .16), float2(.26, -.52)) - .06, m2 = tri2(q.xy, float2(-.10, -.52), float2(.30, -.06), float2(.62, -.52)) - .06; ADD(max(push(m1, q.z - .18, .09, .06), in_), 12) ADD(max(push(m2, q.z - .22, .10, .06), in_), 13)
      ADD(length(q - float3(.32, .33, .22)) - .175, 15) }
""", "if (id < 10.5) m = clay(0xFFFAF2); else if (id < 11.5) m = clay(0x58BEFA); else if (id < 12.5) m = clay(0x1E9E72); else if (id < 13.5) m = clay(0x46D488); else if (id < 14.5) m = clay(0xF4589A); else m = gloss(0xFFBC14);")
