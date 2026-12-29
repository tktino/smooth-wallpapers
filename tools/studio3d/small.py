"""What small rendered things share: the view, the shapes and the stuff they are made of. x and y go from about -1 to 1, z comes toward us.
All are seen from the same place, a little from above and from the left. Ids from 10 on belong to the thing."""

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
