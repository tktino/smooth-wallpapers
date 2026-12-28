// Light that bounces: a small path tracer for rooms made of simple shapes. A room adds map() and look() below.
#include <metal_stdlib>
using namespace metal;
#define U(i) u[i]
#define U3(i) float3(u[i], u[i+1], u[i+2])
constant float PI = 3.14159265;

struct Look {               // what a surface is made of
    float3 col = 0.8; float rough = 0.9; float metal = 0; float coat = 0; float coatrough = 0.03;
    float3 glow = 0; float3 sheen = 0; float thin = 0; float glass = 0; float3 tint = 1; float bs = 0; float bh = 0; };

// ---- chance
struct Rnd { uint s; float f() { s ^= s << 13; s ^= s >> 17; s ^= s << 5; return float(s >> 8) / 16777216.0; } float2 f2() { float a = f(); return float2(a, f()); } };
static uint mixbits(uint x) { x ^= x >> 16; x *= 0x7feb352du; x ^= x >> 15; x *= 0x846ca68bu; x ^= x >> 16; return x; }
static float h1(float3 p) { int3 i = int3(floor(p)); uint n = mixbits(uint(i.x) * 73856093u ^ uint(i.y) * 19349663u ^ uint(i.z) * 83492791u); return float(n >> 8) / 16777216.0; }
static float noise(float3 p) { float3 i = floor(p), f = p - i; f = f * f * f * (f * (f * 6 - 15) + 10);
    return 2 * mix(mix(mix(h1(i), h1(i + float3(1,0,0)), f.x), mix(h1(i + float3(0,1,0)), h1(i + float3(1,1,0)), f.x), f.y),
                   mix(mix(h1(i + float3(0,0,1)), h1(i + float3(1,0,1)), f.x), mix(h1(i + float3(0,1,1)), h1(i + float3(1,1,1)), f.x), f.y), f.z) - 1; }
static float fbm(float3 p, int n = 5) { float s = 0, a = 0.5; for (int i = 0; i < n; i++) { s += a * noise(p); p = p * 2.03 + 7.1; a *= 0.5; } return s; }
static float3 cells(float3 p) { float3 i = floor(p); float a = 9, b = 9, id = 0;     // nearest, second, number
    for (int x = -1; x < 2; x++) for (int y = -1; y < 2; y++) for (int z = -1; z < 2; z++) { float3 c = i + float3(x, y, z);
        float3 q = c + float3(h1(c), h1(c + 57.1), h1(c + 113.7)); float d = length(p - q); if (d < a) { b = a; a = d; id = h1(c + 31.3); } else b = min(b, d); }
    return float3(a, b, id); }
static float3 lin(uint h) { return pow(float3((h >> 16) & 255, (h >> 8) & 255, h & 255) / 255.0, 2.2); }

// ---- shapes: distance, negative inside
static float smin(float a, float b, float k) { float h = max(k - abs(a - b), 0.0) / k; return min(a, b) - h * h * k * 0.25; }
static float box2(float2 p, float2 b, float r = 0) { float2 q = abs(p) - b + r; return length(max(q, 0.0)) + min(max(q.x, q.y), 0.0) - r; }
static float box(float3 p, float3 b, float r = 0.01) { float3 q = abs(p) - b + r; return length(max(q, 0.0)) + min(max(q.x, max(q.y, q.z)), 0.0) - r; }
static float ball(float3 p, float r) { return length(p) - r; }
static float egg(float3 p, float3 r) { float a = length(p / r), b = length(p / (r * r)); return a * (a - 1) / b; }
static float cyl(float3 p, float r, float h, float e = 0.01) { float2 q = float2(length(p.xz) - r + e, abs(p.y) - h + e); return min(max(q.x, q.y), 0.0) + length(max(q, 0.0)) - e; }  // stands upright
static float ringy(float3 p, float R, float r) { return length(float2(length(p.xz) - R, p.y)) - r; }                    // lies flat
static float rod(float3 p, float3 a, float3 b, float r) { float3 q = p - a, d = b - a; return length(q - d * clamp(dot(q, d) / dot(d, d), 0.0, 1.0)) - r; }
static float push(float d2, float z, float h, float e = 0.01) { float2 q = float2(d2 + e, abs(z) - h + e); return min(max(q.x, q.y), 0.0) + length(max(q, 0.0)) - e; } // a flat shape with thickness
static float arch2(float2 p, float w, float h) { return p.y > h ? length(p - float2(0, h)) - w : max(abs(p.x) - w, p.y - h - w); }                     // open below
static float2 rot(float2 p, float a) { float c = cos(a), s = sin(a); return float2(c * p.x + s * p.y, -s * p.x + c * p.y); }
static float curtain(float3 p, float z, float deep, float wide, float seed = 0) { float w = p.x / wide * 6.2832; w += 1.6 * noise(float3(p.x * 1.1 + seed, p.y * .12, seed));
    return (p.z - z - deep * (sin(w) + .35 * sin(w * 2.1 + 1.0 + p.y * .15)) * (0.75 + .25 * noise(float3(p.x * .7, p.y * .3, seed + 4)))) * 0.42; }
// A sofa that bends: R its bow, a half of its angle, c the place of the middle of the bow
static float sofa(float3 p, float3 c, float R, float a, float s = 1.0) { float3 q = p - c; float t = clamp(atan2(q.x, -q.z), -a, a); float r = length(q.xz);
    float3 l = float3(q.x - sin(t) * R, q.y, q.z + cos(t) * R); float u = dot(l.xz, float2(sin(t), -cos(t))), v = dot(l.xz, float2(cos(t), sin(t))); (void) r;
    float seat = box(float3(u + .06 * s, q.y - .26 * s, v), float3(.50, .17, .10) * s, .10 * s);
    float back = box(float3(u - .36 * s, q.y - .50 * s, v), float3(.17, .42, .12) * s, .165 * s);
    float foot = box(float3(u, q.y - .05 * s, v), float3(.40, .06, .02) * s, .02);
    return min(smin(seat, back, .05 * s), foot); }

// ---- stuff
static float vein(float3 p, float f, float w) { float3 q = p + 0.55 * float3(fbm(p * 1.3), fbm(p * 1.3 + 9.1), fbm(p * 1.3 + 21.7)) + .012 * float3(noise(p * 21), noise(p * 21 + 4), noise(p * 21 + 8)); float n = abs(noise(q * f)), k = .45 + .55 * smoothstep(-.3, .3, noise(p * 5 + 2)); return min(.96f, .50f * exp(-n * n / (w * w * 1.3f)) + 1.05f * k * exp(-n * n / (w * w * .10f))); }
static Look marble(float3 p, float3 base, float3 dark, float f = 1.4, float much = 1) { Look m; float a = vein(p, f, .035) * (.35 + .65 * smoothstep(-.2, .35, noise(p * 1.7 + 3))), b = vein(p + 5, f * 2.6, .03) * .35, c = .5 + .5 * fbm(p * 1.6 + 2);
    m.col = mix(base * (.90 + .10 * c), dark, clamp((a * .8 + b * .6 + .16 * smoothstep(.45, .8, c)) * much, 0.0, 1.0)); m.coat = 1; m.coatrough = .06; m.rough = .6; return m; }
static Look travertine(float3 p, float3 base) { Look m; float l = fbm(float3(p.x * .8, p.y * 9 + .6 * noise(p * 1.7), p.z * .8)); float pit = smoothstep(.56, .84, noise(float3(p.x * 22, p.y * 80, p.z * 22)) * .6 + .5 * noise(float3(p.x * 3, p.y * 14, p.z * 3)));
    m.col = base * (1 + .26 * l) * (1 - .55 * pit); m.rough = .75; m.coat = .25; m.coatrough = .3; return m; }
static Look burl(float3 p, float3 a, float3 b) { Look m; float3 q = p * 2.2 + .9 * float3(fbm(p * 2.4), fbm(p * 2.4 + 5), fbm(p * 2.4 + 11)); float r = length(fract(q * .9) - .5) * 7 + 5 * fbm(q * 2.0); float w = .5 + .5 * sin(r * 6.0), line = pow(w, 9.0f), fine = noise(float3(r * 26, q.x * 7, q.y * 7)), pore = smoothstep(.42, .75, noise(q * 95)); float g = w * .5 + .45 * (.5 + .5 * fbm(q * 9, 4) * 2);
    float3 e = cells(q * 3); float eye = smoothstep(.20, .13, e.x), ring = .5 + .5 * sin(e.x * 130); m.col = mix(a, b, clamp(g, 0.0, 1.0)) * (1 - .58 * eye * (.7 + .3 * ring)) * (1 + .36 * fbm(p * 1.3)) * (1 + .09 * fine - .22 * pore - .20 * line); m.coat = 1; m.coatrough = .05; return m; }
static Look wood(float3 p, float3 a, float3 b) { Look m; float g = fbm(float3(p.x * 1.2, p.y * 14 + 1.5 * noise(p * .9), p.z * 14)); float f = noise(float3(p.x * 6, p.y * 160, p.z * 160)); m.col = mix(a, b, clamp(.5 + .9 * g, 0.0, 1.0)) * (1 + .10 * f); m.rough = .5; m.coat = .5; m.coatrough = .25; return m; }
// A floor of boards that run toward the eye: each its own piece of wood, with short fine grain and an end
static Look boards(float3 p, float3 a, float3 b, float w = .15) { Look m; float i = floor(p.x / w), k = fract(sin(i * 12.9898 + 4.1) * 43758.5453); float z = p.z / 1.25 + k * 7, j = floor(z), v = fract(sin((i * 7.13 + j * 3.71) * 12.9898) * 43758.5453);
    float x = p.x - (i + .5) * w; float3 q = float3(x + v * 9, p.z + v * 31, v * 17); float wave = noise(float3(q.x * 9, q.y * 1.9, q.z));
    float g = fbm(float3(q.x * 26 + 1.7 * wave, q.y * 2.6, q.z)), f = noise(float3(q.x * 210, q.y * 17, q.z)), pore = smoothstep(.35, .75, noise(float3(q.x * 330, q.y * 30, q.z + 5)));
    m.col = mix(a, b, clamp(.36 + .34 * v + .62 * g, 0.0, 1.0)) * (1 + .07 * f) * (1 - .16 * pore);
    float s = min(.5 * w - abs(x), 1.25 * min(z - j, 1 - z + j)); m.col *= 1 - .55 * smoothstep(.0022, .0006, s); m.rough = .5; m.coat = .5; m.coatrough = .22; return m; }
static Look velvet(float3 p, float3 c, float s = 1.0) { Look m; float t = p.x + .6 * p.z; float pile = noise(float3(t * 230, p.y * 120, p.z * 70)) * .6 + noise(float3(t * 420, p.y * 230, p.z * 140 + 3)) * .5; float nap = fbm(float3(t * 14 + 2 * p.y, p.y * 3.0, p.z * 4 + 1), 4), hand = smoothstep(-.05, .16, noise(float3(t * 1.7 + .8 * p.y, p.y * 1.5 - .5 * t, p.z * 1.2)) + .12 * nap);
    float k = .80 + .10 * pile + .13 * nap + .12 * (hand - .5); m.col = c * max(k, .15f); m.sheen = (c * 1.7 + .05) * s * (1 + .20 * pile + .30 * nap + .36 * (hand - .5)); m.rough = 1; m.bs = 190; m.bh = .00032; return m; }
static Look paint(float3 p, float3 c) { Look m; m.col = c * (1 + .03 * fbm(p * 1.7) + .030 * noise(p * 190)); m.rough = .9; m.coat = .30; m.coatrough = .45; m.bs = 130; m.bh = .00022; return m; }
static Look plaster(float3 p, float3 c, float s = 1) { Look m; s = min(s, 1.2f); float grain = noise(p * 170) * .6 + noise(p * 330 + 5) * .5, trowel = fbm(float3(p.x * 3.2 + 1.2 * p.y, p.y * 7 - 1.5 * p.x, p.z * 4), 4); m.col = c * (1 + .04 * s * fbm(p * 1.4) + .035 * s * trowel + .06 * s * grain); m.rough = 1; m.bs = 75; m.bh = .00050 * s; return m; }
static Look lacquer(float3 c, float r = .015) { Look m; m.col = c; m.coat = 1; m.coatrough = r; return m; }
static Look steel(float3 c, float r = .08) { Look m; m.col = c; m.metal = 1; m.rough = r; return m; }
static Look gilt(float3 p, float3 c) { Look m; float a = noise(float3(p.x * 5, p.y * 260, p.z * 9)) * .6 + noise(float3(p.x * 11, p.y * 480, 3)) * .4; m.col = c * (1 + .05 * fbm(p * 2.2) + .09 * a); m.coat = 1; m.coatrough = .22 + .06 * a; m.sheen = c * .5; m.bs = 70; m.bh = .0003; return m; }
static Look glassy(float3 tint) { Look m; m.glass = 1; m.tint = tint; m.col = 1; return m; }
static Look cloth(float3 p, float3 c) { Look m; float s = p.x + .17 * p.z, t = p.y + .83 * p.z; float v = noise(float3(s * 200, t * 7, 1)), h = noise(float3(s * 7, t * 200, 7)); m.col = c * (1 + .11 * v + .10 * h + .05 * fbm(p * 2)); m.sheen = c * .35; m.bs = 160; m.bh = .00025; return m; }
static Look shine(float3 c) { Look m; m.col = 0; m.glow = c; return m; }

static float gem(float3 p, float3 c, float s) { float3 q = abs(p - c); return (q.x + q.y + q.z - s) * .5773; }
static float squiggle(float3 p, float A, float k, float r) { float a = A * sin(p.y * k), sl = A * k * cos(p.y * k); return length(float2((p.x - a) / sqrt(1 + sl * sl), p.z)) - r; }
// The same curve measured exactly, from -h to h, with round ends: no lumps at the bends and nothing cut flat.
static float worm(float3 p, float A, float k, float r, float h) {
    float far = box(p, float3(A, h, 0), 0) - r; if (far > .3) return far;
    float t = 0, best = 1e9; for (int i = 0; i <= 16; i++) { float y = h * (i / 8.0 - 1); float d = length_squared(p - float3(A * sin(y * k), y, 0)); if (d < best) { best = d; t = y; } }
    for (float s = h / 16; s > h / 5000; s *= .5) { for (int e = -1; e <= 1; e += 2) { float y = clamp(t + e * s, -h, h); float d = length_squared(p - float3(A * sin(y * k), y, 0)); if (d < best) { best = d; t = y; } } }
    return sqrt(best) - r;
}
static float pleats(float3 p, float r0, float r1, float h, float n, float deep) { float t = atan2(p.z, p.x); float k = clamp((p.y + h) / (2 * h), 0.0, 1.0); float r = length(p.xz) - mix(r0, r1, k) - deep * cos(t * n); return max(abs(r) * .7 - .006, abs(p.y) - h); }
static float3 terrazzo(float3 p, float3 base, float3 a, float3 b, float3 c) { float3 k = cells(p * 11), l = cells(p * 25 + 7); float3 z = base * (1 + .05 * fbm(p * 5)); if (l.x < .25 && l.z > .35) z = l.z > .7 ? b : a; if (k.x < .33 && k.z > .3) z = k.z > .77 ? c : (k.z > .53 ? b : a); return z; }

//ROOM

// ---- light
struct Ray { float3 o, d; };
static float3 normal(float3 p, constant float *u, bool clear, float e) { float3 n = 0; for (int i = 0; i < 4; i++) { float3 k = 0.5773 * (2.0 * float3((((i + 3) >> 1) & 1), ((i >> 1) & 1), (i & 1)) - 1.0); n += k * map(p + k * e, u, clear).x; } return normalize(n); }
static float2 march(Ray r, constant float *u, bool clear, float far, float side = 1) { float t = 0.002; float2 h = 0; for (int i = 0; i < 260 && t < far; i++) { h = map(r.o + r.d * t, u, clear); h.x *= side; if (h.x < 0.00035 + 0.00005 * t) return float2(t, h.y); t += h.x * 0.92; } return float2(-1, 0); }
static bool free_(Ray r, constant float *u, float far) { float t = 0.01; for (int i = 0; i < 140 && t < far; i++) { float h = map(r.o + r.d * t, u, false).x; if (h < 0.0003) return false; t += max(h, 0.0015) * 0.95; } return true; }

// A window that nobody sees: the sun comes only through it. kind 0 no window, 1 plane x = at, 2 plane z = at, 3 plane y = at
static float pane(float3 p, float3 l, constant float *u) { int k = int(U(19)); if (k == 0) return 1; float at = U(20); int ax = k == 1 ? 0 : (k == 2 ? 2 : 1); if (abs(l[ax]) < 1e-4) return 0; float t = (at - p[ax]) / l[ax]; if (t < 0) return 1; float3 q = p + l * t;
    float2 w = k == 1 ? q.zy : (k == 2 ? q.xy : q.xz); w -= float2(U(21), U(22)); float2 h = float2(U(23), U(24)); int nx = int(U(25)), ny = int(U(26));
    float d = U(27) > .5 ? (w.y > 0 ? length(w) - h.x : max(abs(w.x) - h.x, -w.y - h.y)) : max(abs(w.x) - h.x, abs(w.y) - h.y); if (d > 0) return 0;
    float2 g = (w + h) / (2 * h) * float2(nx, ny); float2 f = abs(fract(g + .5) - .5) * (2 * h) / float2(nx, ny); bool ex = g.x < .5 || g.x > nx - .5, ey = g.y < .5 || g.y > ny - .5; float bar = .028; if ((f.x < bar && !ex) || (f.y < bar && !ey)) return 0;
    if (U(28) > 0) { float a = 0; for (int i = 0; i < 5; i++) { float2 c = float2(h1(float3(i, 1, 7)) - .5, h1(float3(i, 2, 7)) - .5) * 2 * h; float2 q2 = rot(w - c, .5 + i * .9); for (int j = -6; j < 7; j++) { float2 s = q2 - float2(j * .13, .02 * j * j * .3); s = rot(s, (j & 1) ? .85 : -.85); s.x -= .17; float2 e = float2(.17, .045); if (length(s / e) < 1) a = 1; } } if (a > 0) return 1 - U(28); }
    return 1; }
static float3 around(float3 d, constant float *u) {        // what stands behind the camera: a calm room with one large window
    float3 c = U3(30) * (.62 + .38 * d.y) ; float3 b = normalize(U3(33)); float3 x = normalize(cross(float3(0, 1, 0), b)), y = cross(b, x); float k = dot(d, b);
    if (k > 0) { float2 q = float2(dot(d, x), dot(d, y)) / k; float s = U(39); float e = box2(q, float2(s, s * 1.5)); float m = smoothstep(.05, -.05, e); float2 g = abs(fract(float2(q.x / s, q.y / s) * 1.0 + .5) - .5); m *= 1 - .85 * smoothstep(.05, .03, min(g.x, g.y) * s) * step(e, 0.0); c += U3(36) * m; }
    return c; }
static float3 cosine(float3 n, float2 r) { float a = 2 * PI * r.x, z = 1 - 2 * r.y, s = sqrt(max(0.0, 1 - z * z)); return normalize(n + float3(s * cos(a), s * sin(a), z) * .9999); }
static float3 blur(float3 d, float rough, float2 r) { float a = rough * rough; float3 w = d; float3 x = normalize(abs(w.y) < .99 ? cross(float3(0,1,0), w) : cross(float3(1,0,0), w)), y = cross(w, x); float ph = 2 * PI * r.x, c = sqrt((1 - r.y) / (1 + (a * a - 1) * r.y)), s = sqrt(max(0.0, 1 - c * c)); float3 h = normalize(x * s * cos(ph) + y * s * sin(ph) + w * c); return h; }

static float3 direct(float3 p, float3 n, constant float *u, thread Rnd &q) { float3 c = 0;
    float3 l = normalize(U3(12)); float3 sc = U3(15); if (sc.x + sc.y + sc.z > 0) { float3 j = normalize(l + U(18) * (float3(q.f(), q.f(), q.f()) - .5)); float k = dot(n, j); if (k > 0) { float w = pane(p, j, u); if (w > 0 && free_({p + n * .006, j}, u, 30)) c += sc * k * w; } }
    for (int i = 0; i < 3; i++) { int b = 40 + i * 7; float r = U(b + 3); if (r <= 0) continue; float3 o = U3(b) - p; float d2 = dot(o, o), d = sqrt(d2); if (d < r * 1.02) continue; float3 w = o / d; float cm = sqrt(max(0.0, 1 - r * r / d2)); float ct = 1 - q.f() * (1 - cm), st = sqrt(1 - ct * ct), ph = 2 * PI * q.f(); float3 x = normalize(abs(w.y) < .99 ? cross(float3(0,1,0), w) : cross(float3(1,0,0), w)), y = cross(w, x); float3 v = x * st * cos(ph) + y * st * sin(ph) + w * ct; float k = dot(n, v); if (k <= 0) continue; if (free_({p + n * .006, v}, u, d - r - .02)) c += U3(b + 4) * k * 2 * (1 - cm); }
    return c; }

kernel void trace(device float4 *sum [[buffer(0)]], device float4 *alb [[buffer(1)]], device float4 *nor [[buffer(2)]], constant float *u [[buffer(3)]], uint2 g [[thread_position_in_grid]]) {
    uint W = uint(U(0)), H = uint(U(1)), y0 = uint(U(62)); uint2 px = uint2(g.x, g.y + y0); if (px.y >= H) return; uint i = px.y * W + px.x; Rnd q{mixbits(i * 9781u + uint(U(2)) * 26699u + 77u) | 1u}; int spp = int(U(3));
    for (int s = 0; s < spp; s++) { float2 j = q.f2() + q.f2() - .5; float sx = (px.x + j.x) / W - .5, sy = (px.y + j.y) / H - .5; float size = U(7), D = U(8);
        float3 o = U3(4), t = o + float3(U(9) + sx * size * W / H, U(10) - sy * size, -D); Ray r{o, normalize(t - o)}; if (U(29) > 0) { r.o = float3(t.x, t.y, o.z); r.d = float3(0, 0, -1); }
        float3 c = 0, f = 1; float3 a0 = 1, n0 = 0; float d0 = 40, id0 = 0; bool spec = true; float side = 1; float3 inside = 1;
        for (int b = 0; b < 9; b++) { float2 h = march(r, u, true, 40, side); if (h.x < 0) { float3 e = around(r.d, u); c += f * (b == 0 ? e : min(e, 12.0)); break; }
            if (side < 0) f *= pow(inside, h.x);
            float3 p = r.o + r.d * h.x; float3 n = normal(p, u, true, .0006) ; if (side < 0) n = -n; if (dot(n, r.d) > 0) n = normalize(n - 1.01 * dot(n, r.d) * r.d); Look m = look(h.y, p, n, u); float3 gn = n; if (h.y >= 50 && h.y < 53 && U(11) == 1) { m = Look(); m.col = float3(.88, .84, .78); m.coat = 1; m.coatrough = .05; h.y = 49; }
            if (m.bh > 0) { float e = .15 / m.bs; float z = fbm(p * m.bs, 3); float3 k = float3(fbm((p + float3(e,0,0)) * m.bs, 3), fbm((p + float3(0,e,0)) * m.bs, 3), fbm((p + float3(0,0,e)) * m.bs, 3)) - z; k = k / e * m.bh; n = normalize(n - (k - n * dot(k, n))); if (dot(n, r.d) > -.02) n = gn; }
            float cs = max(-dot(n, r.d), 0.0); float fr = pow(1 - cs, 5.0);
            if (b == 0) { a0 = m.glow.x + m.glow.y + m.glow.z > 0 ? float3(1) : (m.glass > 0 ? float3(1) : m.col); n0 = n; d0 = h.x; id0 = h.y; }
            if (any(m.glow > 0)) { bool lamp = h.y >= 50 && h.y < 53; if (!lamp || spec) { float g = max(m.glow.x, max(m.glow.y, m.glow.z)); c += f * m.glow * min(1.0, (b == 0 ? 5.0 : 9.0) / g); } if (lamp || all(m.col == 0)) break; }
            if (m.glass > 0) { float eta = side > 0 ? 1 / 1.46 : 1.46; float F = .035 + .965 * fr; float3 v = refract(r.d, n, eta); if (length(v) < .1) F = 1; if (q.f() < F) { r = {p + n * .003, reflect(r.d, n)}; } else { r = {p - n * .004, v}; side = -side; inside = m.tint; } spec = true; continue; }
            if (m.metal > 0) { float3 hn = blur(n, m.rough, q.f2()); float3 v = reflect(r.d, hn); if (dot(v, gn) <= 0) v = reflect(r.d, n); f *= mix(m.col, float3(1), fr * .8); r = {p + gn * .002, normalize(v)}; spec = true; if (max(f.x, max(f.y, f.z)) < .02) break; continue; }
            if (m.coat > 0) { float F = m.coat * (.045 + .955 * fr * (1 - .7 * m.coatrough)); float P = b == 0 ? max(F, .3f) : F; if (q.f() < P) { f *= F / P; float3 v = reflect(r.d, blur(n, m.coatrough, q.f2())); if (dot(v, gn) <= 0) v = reflect(r.d, n); r = {p + gn * .002, normalize(v)}; spec = true; continue; } f *= (1 - F) / (1 - P); }
            float3 col = m.col; if (any(m.sheen > 0)) col = min(col * .55 + m.sheen * pow(1 - cs, 1.8), .92);
            f *= col; float3 nn = n; if (m.thin > 0 && q.f() < m.thin) { nn = -n; gn = -gn; }
            float3 z = direct(p + gn * .001, nn, u, q); c += f * (b == 0 ? z : min(z, 10.0)); r = {p + gn * .003, cosine(nn, q.f2())}; spec = false; if (side < 0) side = 1;
            if (dot(r.d, gn) <= 0) r.d = normalize(reflect(r.d, gn)); if (b > 2) { float k = min(.95, max(f.x, max(f.y, f.z))); if (q.f() > k) break; f /= k; } }
        float lum = max(c.x, max(c.y, c.z)); if (lum > 14) c *= 14 / lum; if (any(isnan(c))) c = 0;
        sum[i] += float4(c, 1); alb[i] += float4(a0, id0 >= 10 ? 1 : 0); nor[i] += float4(n0, d0); } }

// Smooths what is left of the grain, but not across edges
kernel void calm(device float4 *a [[buffer(0)]], device float4 *b [[buffer(1)]], device float4 *alb [[buffer(2)]], device float4 *nor [[buffer(3)]], constant float *u [[buffer(4)]], uint2 g [[thread_position_in_grid]]) {
    int W = int(U(0)), H = int(U(1)), st = int(U(2)); float sig = U(3); int i = g.y * W + g.x; float4 c = a[i], n = nor[i]; float3 s = 0; float w = 0; float k[3] = {.375, .25, .0625}; float lc = dot(c.xyz, float3(.3, .6, .1)); float ca = alb[i].w;
    for (int y = -2; y <= 2; y++) for (int x = -2; x <= 2; x++) { int2 p = int2(g) + int2(x, y) * st; if (p.x < 0 || p.y < 0 || p.x >= W || p.y >= H) continue; int j = p.y * W + p.x; float4 m = nor[j]; float l = dot(a[j].xyz, float3(.3, .6, .1));
        float v = k[abs(x)] * k[abs(y)] * pow(max(dot(normalize(n.xyz + 1e-5), normalize(m.xyz + 1e-5)), 0.0), 48.0) * exp(-abs(m.w - n.w) / (.02 * st + .01)) * exp(-abs(l - lc) / (sig * (sqrt(lc) + .03))) * exp(-abs(alb[j].w - ca) * 6) * exp(-length(alb[j].xyz - alb[i].xyz) * 3); s += a[j].xyz * v; w += v; }
    b[i] = float4(s / max(w, 1e-5), c.w); }
