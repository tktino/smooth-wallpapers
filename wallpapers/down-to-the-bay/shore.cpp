// Dunes with tall grass by a quiet bay. Every blade is a bent strip of its own, lit by a low sun or by the moon, and throws its shadow on the sand.
// shore <out.raw> <width> <height> <focal in widths> <horizon 0..1> <night 0|1> <samples> <phase 0..1> <wide 0|1>
#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <vector>
#include <algorithm>
#include <omp.h>
using namespace std; typedef float F;
struct V { F x, y, z; V(F a = 0, F b = 0, F c = 0) : x(a), y(b), z(c) {} V operator+(V o) const { return {x + o.x, y + o.y, z + o.z}; } V operator-(V o) const { return {x - o.x, y - o.y, z - o.z}; } V operator*(F k) const { return {x * k, y * k, z * k}; } V operator*(V o) const { return {x * o.x, y * o.y, z * o.z}; } };
F dot(V a, V b) { return a.x * b.x + a.y * b.y + a.z * b.z; } V cross(V a, V b) { return {a.y * b.z - a.z * b.y, a.z * b.x - a.x * b.z, a.x * b.y - a.y * b.x}; } V norm(V a) { return a * (1 / sqrtf(dot(a, a) + 1e-20f)); }
F cl(F a, F l = 0, F h = 1) { return a < l ? l : a > h ? h : a; } F mix(F a, F b, F t) { return a + (b - a) * t; } V mix(V a, V b, F t) { return a + (b - a) * t; } F sm(F a, F b, F x) { x = cl((x - a) / (b - a)); return x * x * (3 - 2 * x); }
V hex(int c) { auto f = [](int v) { return powf(v / 255.f, 2.2f); }; return {f(c >> 16 & 255), f(c >> 8 & 255), f(c & 255)}; }
unsigned hs(int x, int y, int s) { unsigned h = x * 374761393u + y * 668265263u + s * 2246822519u; h = (h ^ h >> 13) * 1274126177u; return h ^ h >> 16; }
F rn(int x, int y, int s) { return (hs(x, y, s) & 0xffffff) / 16777216.f; }
F noise(F x, F y, int s) { int i = floorf(x), j = floorf(y); F u = x - i, v = y - j; u = u * u * u * (u * (u * 6 - 15) + 10); v = v * v * v * (v * (v * 6 - 15) + 10); return mix(mix(rn(i, j, s), rn(i + 1, j, s), u), mix(rn(i, j + 1, s), rn(i + 1, j + 1, s), u), v) * 2 - 1; }
F fbm(F x, F y, int s, int o) { F a = 0, k = .5; for (int i = 0; i < o; i++) { a += k * noise(x, y, s + i); F t = x * 1.6f - y * 1.2f; y = x * 1.2f + y * 1.6f; x = t; k *= .5; } return a; }
bool wide;
F mound(F x, F y, F cx, F cy, F rx, F ry, F h, F turn) { F c = cosf(turn), s = sinf(turn), u = ((x - cx) * c + (y - cy) * s) / rx, v = (-(x - cx) * s + (y - cy) * c) / ry; return h * expf(-(u * u + v * v)); }
F land(F x, F y) {
    F h = mound(x, y, 2.5, 6.0, 1.75, 2.3, 1.42, .25) + mound(x, y, -2.75, 8.2, 1.7, 2.4, 1.12, -.3) + mound(x, y, 6.5, 12, 3.2, 4, 1.9, .2) + mound(x, y, -7.5, 12.5, 3.2, 3.4, 1.75, 0) + mound(x, y, 9.5, 5.5, 3, 3.5, 1.5, 0) + mound(x, y, -8.5, 3.5, 2.4, 2.4, .35, 0);
    h += .20f * fbm(x * .35f + 3, y * .35f, 5, 3) * sm(1, 5, y) + .035f * fbm(x * 1.4f, y * 1.4f, 9, 3); return h - 2.1f * sm(8.5, 24, y) - .22f * expf(-x * x / 1.8f) * sm(2, 6, y);
}
const F X0 = -26, Y0 = 0, GS = 56; const int GN = 4480; vector<F> grid; const F SEA = -1.25f;
F hg(F x, F y) { F u = cl((x - X0) / GS * GN, 0, GN - 2), v = cl((y - Y0) / GS * GN, 0, GN - 2); int i = u, j = v; u -= i; v -= j; F *p = &grid[j * GN + i]; return mix(mix(p[0], p[1], u), mix(p[GN], p[GN + 1], u), v); }
V hn(F x, F y) { F e = .02; return norm({hg(x - e, y) - hg(x + e, y), hg(x, y - e) - hg(x, y + e), 2 * e}); }
bool night; V L, SUN, AMB, HOR, ZEN; int W, H, SS, PW, PH; F foc, hor; const F EYE = 1.55; V eye;
V sky(V d) { if (wide && d.z > 0) d.z = min(.98f, d.z * 2.25f); F e = asinf(cl(d.z, -1, 1)), az = atan2f(d.x, d.y), t = cl(e / .62f); V c;
    if (!night) { V a = hex(0xF6C99A), b = hex(0xD9A79A), m = hex(0x748CA6), n = hex(0x3D698E), z = hex(0x264F78); c = t < .10f ? mix(a, b, sm(0, .10, t)) : t < .26f ? mix(b, m, sm(.10, .26, t)) : t < .46f ? mix(m, n, sm(.26, .46, t)) : mix(n, z, sm(.46, 1, t)); c = c + hex(0xFFB46A) * (.55f * expf(-powf((az + .75f) / .55f, 2)) * expf(-e * 9)); }
    else { V a = hex(0x44587A), m = hex(0x24365A), z = hex(0x0B1428); c = t < .28f ? mix(a, m, sm(0, .28, t)) : mix(m, z, sm(.28, .9, t)); }
    if (e > .004f) { F q = 1 / (d.z + .12f), n = fbm(d.x * q * .75f + 4, d.y * q * 2.6f, 71, 5), k = sm(.02, .42, n) * sm(.01, .06, e) * (1 - sm(.12, .30, e)); c = mix(c, night ? hex(0x4A5C7E) : mix(hex(0xF7B893), hex(0xE8D3CE), sm(.03, .2, e)), k * (night ? .35f : .55f)); }
    return c; }
int SN = 7000; vector<F> smap; V lx, ly; F sx0 = 1e9, sx1 = -1e9, sy0 = 1e9, sy1 = -1e9;
F shade(V p, F bias) { V q = p - V(0, 7, 0); F u = (dot(q, lx) - sx0) / (sx1 - sx0) * SN, v = (dot(q, ly) - sy0) / (sy1 - sy0) * SN, d = dot(q, L); if (u < 4 || v < 4 || u > SN - 5 || v > SN - 5) return 1; F s = 0; int i = u, j = v; for (int b = -2; b <= 2; b++) for (int a = -2; a <= 2; a++) s += smap[(j + b) * SN + i + a] > d + bias ? 0 : 1; return s / 25; }
F sunland(V p) { F s = 1; for (F t = .08; t < 14; t *= 1.22f) { V q = p + L * t; F g = q.z - hg(q.x, q.y); s = min(s, .5f + g / (t * .03f)); if (s <= 0) return 0; if (q.z > 2.2) break; } return cl(s); }
struct Px { F r, g, b, z, on; };
struct Vx { F x, y, z; V c; F u; };
template <class P> void tri(const Vx &a, const Vx &b, const Vx &c, int w, int h, P put, int y0, int y1) { F d = (b.x - a.x) * (c.y - a.y) - (c.x - a.x) * (b.y - a.y); if (fabsf(d) < 1e-9f) return; d = 1 / d; int xa = max(0, (int)ceilf(min({a.x, b.x, c.x}) - .5f)), xb = min(w - 1, (int)floorf(max({a.x, b.x, c.x}) - .5f)), ya = max(y0, (int)ceilf(min({a.y, b.y, c.y}) - .5f)), yb = min(y1 - 1, (int)floorf(max({a.y, b.y, c.y}) - .5f));
    for (int y = ya; y <= yb; y++) for (int x = xa; x <= xb; x++) { F px = x + .5f, py = y + .5f, v = ((px - a.x) * (c.y - a.y) - (c.x - a.x) * (py - a.y)) * d, q = ((b.x - a.x) * (py - a.y) - (px - a.x) * (b.y - a.y)) * d; if (v < 0 || q < 0 || v + q > 1) continue; put(x, y, 1 - v - q, v, q); } }
struct Blade { V p[9]; F w[9]; V side; F tone, dry, len; int head; };
int main(int n, char **a) {
    const char *out = a[1]; W = atoi(a[2]); H = atoi(a[3]); foc = atof(a[4]) * W; hor = atof(a[5]) * H; night = atoi(a[6]); SS = atoi(a[7]); F phase = atof(a[8]); wide = atoi(a[9]); PW = W * SS; PH = H * SS; F f = foc * SS;
    L = norm(night ? V(-.62, .40, .52) : V(-.80, .50, .25)); SUN = night ? hex(0x9CBCFA) * .52f : hex(0xFFC48C) * 2.9f; AMB = night ? hex(0x34508A) * .46f : hex(0x86A6DA) * .92f; HOR = night ? hex(0x3F5274) : hex(0xE9BFA0);
    grid.resize((size_t)GN * GN);
#pragma omp parallel for schedule(dynamic, 16)
    for (int j = 0; j < GN; j++) for (int i = 0; i < GN; i++) grid[(size_t)j * GN + i] = land(X0 + GS * i / GN, Y0 + GS * j / GN);
    eye = V(0, 0, hg(0, 0) + EYE); vector<Blade> B;
    // where the grass stands: on the crowns of the dunes, in clumps, never on the way down to the water
    for (int j = 0; j < 190; j++) for (int i = 0; i < 260; i++) { F x = -13 + i * .1f + rn(i, j, 1) * .1f, y = 2.2f + j * .1f + rn(i, j, 2) * .1f, h = hg(x, y), crown = sm(.42, .95, h + .25f * fbm(x * .9f, y * .9f, 31, 3) + (y > 9 ? .55f * sm(9, 16, y) : 0)), near_ = 1 - sm(14, 21, y); if (y < 4.0 && fabsf(x) < 2.4) continue; F keep = crown * near_ * .62f; if (rn(i, j, 3) > keep) continue;
        F size = (.50f + .60f * rn(i, j, 4)) * mix(.45f, 1.f, sm(.05f, .5f, keep)); int m = (14 + 34 * rn(i, j, 5)) * (y < 9 ? 1.5f : 1); F green = cl(.5f + .9f * fbm(x * .7f, y * .7f, 41, 2) + .35f * (rn(i, j, 6) - .5f));
        for (int k = 0; k < m; k++) { int s = 100 + k * 8; F t = 6.2832f * rn(i, j, s), r = .085f * sqrtf(rn(i, j, s + 1)), out_ = .10f + .62f * powf(rn(i, j, s + 2), 1.5f); Blade b; b.len = size * (.55f + .5f * rn(i, j, s + 3)); V o(x + r * cosf(t), y + r * sinf(t), 0); o.z = hg(o.x, o.y) - .02f;
            F tw = t + (rn(i, j, s + 4) - .5f) * 1.2f, gust = .05f * sinf(6.2832f * phase + x * .9f + y * .5f) + .02f * sinf(12.566f * phase + x * 2.1f + rn(i, j, s) * 6), lean = .26f + gust; V dir(cosf(tw) * out_ + lean, sinf(tw) * out_ + .05f, 0); F bend = .35f + 1.1f * rn(i, j, s + 5); b.head = rn(i, j, s + 6) < .035f; if (b.head) { bend *= .35f; b.len *= 1.22f; dir = dir * .55f; }
            F w = (.0022f + .0020f * rn(i, j, s + 7)) * (y > 9 ? 1.5f : 1); V at = o; F seg = b.len / 8; for (int q = 0; q < 9; q++) { F u = q / 8.f; b.p[q] = at; b.w[q] = w * (u < .15f ? .75f + 1.6f * u : powf(1 - u, .55f) * 1.08f) + .00015f; if (b.head) b.w[q] = u < .74f ? .0011f : .0011f + .0052f * sinf(3.1416f * cl((u - .72f) / .30f)); F g = u * bend; V d = norm({dir.x * (.25f + 1.5f * g), dir.y * (.25f + 1.5f * g), 1 - .85f * g * g * hypotf(dir.x, dir.y)}); at = at + d * seg; }
            b.side = norm(cross(b.p[5] - b.p[0], V(cosf(tw + 1.3f), sinf(tw + 1.3f), .1f))); b.tone = .75f + .5f * rn(i, j, s + 2); b.dry = cl(1 - green + .7f * (rn(i, j, s + 5) - .45f)); if (b.head) b.dry = 1; B.push_back(b); } }
    fprintf(stderr, "%zu blades\n", B.size());
    // the light's own view of the grass
    lx = norm(cross(V(0, 0, 1), L)); ly = cross(L, lx); for (auto &b : B) if (b.p[0].y < 13 && fabsf(b.p[0].x) < 9) for (int q = 0; q < 9; q += 4) { V p = b.p[q] - V(0, 7, 0); F u = dot(p, lx), v = dot(p, ly); sx0 = min(sx0, u - .1f); sx1 = max(sx1, u + .1f); sy0 = min(sy0, v - .1f); sy1 = max(sy1, v + .1f); } smap.assign((size_t)SN * SN, -1e9f); int T = omp_get_max_threads();
#pragma omp parallel for
    for (int t = 0; t < T; t++) { int y0 = (long)SN * t / T, y1 = (long)SN * (t + 1) / T; F px = (sx1 - sx0) / SN; for (auto &b : B) { Vx v[18]; for (int q = 0; q < 9; q++) for (int e = 0; e < 2; e++) { V p = b.p[q] + b.side * (b.w[q] * (e ? 1 : -1)) - V(0, 7, 0); v[q * 2 + e] = {(dot(p, lx) + (e ? px : -px) * .6f - sx0) / (sx1 - sx0) * SN, (dot(p, ly) - sy0) / (sy1 - sy0) * SN, dot(p, L), V(), 0}; }
        for (int q = 0; q < 16; q++) { auto &A = v[q], &C = v[q + 1], &D = v[q + 2]; tri(A, C, D, SN, SN, [&](int x, int y, F i, F j, F k) { F d = i * A.z + j * C.z + k * D.z; F &s = smap[(size_t)y * SN + x]; if (d > s) s = d; }, y0, y1); } } }
    vector<Px> P((size_t)PW * PH);
#pragma omp parallel for schedule(dynamic, 8)
    for (int y = 0; y < PH; y++) for (int x = 0; x < PW; x++) { V d = norm({(x + .5f - PW * .5f) / f, 1, (hor * SS - y - .5f) / f}); Px &o = P[(size_t)y * PW + x]; F t = 0; bool hit = false; if (d.z < .30f) { t = .6f; for (int k = 0; k < 260; k++) { V p = eye + d * t; if (p.y > 30 || p.z > 3) break; F g = p.z - max(hg(p.x, p.y), -9.f); if (g < .0006f * t) { hit = true; break; } t += max(g * .55f, .0012f * t); } }
        F ts = d.z < -1e-5f ? (SEA - eye.z) / d.z : 1e9; V c;
        if (hit && t < ts) { V p = eye + d * t; V nn = hn(p.x, p.y); F fade = expf(-t * t * .007f) * (1 - .75f * sm(.5, 1.1, hg(p.x, p.y))); F wx = p.x + .32f * fbm(p.x * .9f, p.y * .9f, 51, 3), wy = p.y + .55f * fbm(p.x * .8f + 9, p.y * .8f, 52, 3), ph = (wy * .93f + wx * .36f) * 56; F rip = .72f + .5f * fbm(p.x * 1.3f, p.y * 1.3f, 53, 2); F sl = (cosf(ph) + .35f * cosf(2 * ph + .9f)) * .27f * fade * rip; nn = norm(nn + V(-.36f * sl, -.93f * sl, 0) + V(noise(p.x * 420, p.y * 420, 61), noise(p.x * 420, p.y * 420, 62), 0) * (.13f * expf(-t * .28f)));
            F grain = 1 + expf(-t * .30f) * (.10f * noise(p.x * 420, p.y * 420, 63) + .22f * noise(p.x * 1100, p.y * 1100, 66)) + .05f * fbm(p.x * 3, p.y * 3, 64, 4); V al = mix(hex(0xD0BA9E), hex(0xC2A888), .5f + .5f * fbm(p.x * .8f, p.y * .8f, 65, 3)) * grain; al = mix(al, hex(0x8D7355), .7f * sm(-.75, -1.15, p.z)); F s = sunland(p + V(0, 0, .004f)) * shade(p + nn * .012f, .015f), grass = 1 - .45f * sm(.5, 1.0, hg(p.x, p.y)) * (p.y > 4);
            c = al * (SUN * (max(0.f, dot(nn, L)) * s) + AMB * ((.55f + .45f * nn.z) * grass) + HOR * (.10f * (1 - nn.z + .2f))); c = mix(HOR, c, expf(-t / 95)); }
        else if (d.z < 0 && ts < 4000) { t = ts; V p = eye + d * t; F k = 1 / (1 + t * .02f); V nn = norm({.05f * k * fbm(p.x * .7f, p.y * 2.2f, 81, 4), .22f * k * fbm(p.x * .5f + 7, p.y * 1.9f, 82, 4), 1}); V r = d - nn * (2 * dot(d, nn)); r.z = fabsf(r.z) + .012f; F fr = .04f + .96f * powf(1 - cl(-dot(d, nn)), 5); c = mix(night ? hex(0x16283F) : hex(0x3E6474), sky(norm(r)), cl(fr * 1.05f + .12f)); F foam = sm(.55, .9, 1 - fabsf(p.z - hg(p.x, p.y)) * 9) * (p.y < 40); c = mix(c, night ? hex(0x6C7F9F) : hex(0xE8D8CC), .7f * foam); c = mix(HOR, c, expf(-t / 420)); }
        else { t = 1e8; c = sky(d); }
        if (t > 60) { F az = d.x / d.y, z = d.z / d.y; for (int k = 0; k < 2; k++) { F top = k == 0 ? .030f * sm(-.02, -.42, az) + .012f * sm(.1, .5, az) : .020f * sm(.05, .55, az) + .006f * sm(-.6, -.2, az) * 0; top *= 1 + .5f * fbm(az * 9 + k * 5, 1, 90 + k, 4); F low = SEA / 1500; if (z < top && z > low - .0015f) c = mix(HOR, night ? hex(0x1C2A44) : hex(0x6E7F93), k ? .72f : .50f); } }
        F cx = (x + .5f) / PW - .5f, cy = (y + .5f) / PH; bool behind = fabsf(cx) < (wide ? .16f : .45f) && cy > .05f && cy < .25f; if (night && t > 1e7 && d.z > .05f && !behind) { F u = atan2f(d.x, d.y) * 26, v = asinf(d.z) * 26; int i = floorf(u), j = floorf(v); F q = rn(i, j, 7); if (q > .84f) { F X = i + .2f + .6f * rn(i, j, 8), Y = j + .2f + .6f * rn(i, j, 9), D = hypotf(u - X, v - Y) / 26 * f / SS * (wide ? 2200.f : 1082.f) / W, b = q > .972f ? 1.0f : .42f; c = c + hex(0xDCE6FF) * (b * expf(-D * D / (q > .972f ? 2.2f : 1.1f)) * sm(.05, .25, d.z)); } }
        o = {c.x, c.y, c.z, t * 1.f, hit && t < ts ? 1.f : 0.f}; if (t < 1e7) o.z = t * d.y; else o.z = 1e9; }
#pragma omp parallel for schedule(dynamic, 1)
    for (int t = 0; t < T * 6; t++) { int y0 = (long)PH * t / (T * 6), y1 = (long)PH * (t + 1) / (T * 6); for (auto &b : B) { if (b.p[0].y < 1) continue; F ytop = 1e9, ybot = -1e9; for (int q = 0; q < 9; q++) { F v = hor * SS - (b.p[q].z - eye.z) / b.p[q].y * f; ytop = min(ytop, v); ybot = max(ybot, v); } if (ybot < y0 || ytop > y1) continue; Vx v[18];
        for (int q = 0; q < 9; q++) { F u = q / 8.f; V tan_ = norm(b.p[min(8, q + 1)] - b.p[max(0, q - 1)]), nn = norm(cross(tan_, b.side)); V vd = norm(eye - b.p[q]); F nl = dot(nn, L), hair = sqrtf(max(0.f, 1 - powf(dot(tan_, L), 2))); bool same = (nl > 0) == (dot(nn, vd) > 0); V g = mix(hex(0x71813B), hex(0xCDB478), cl(b.dry + .45f * u * u)); if (b.head) g = u > .7f ? hex(0xD9BE8C) : hex(0xB3A468); g = g * b.tone; F s = shade(b.p[q] + L * .03f, .03f), ao = .22f + .78f * powf(u, .75f); V trans = g * V(1.15f, 1.1f, .62f);
            V c = g * AMB * (ao * (.75f + .25f * tan_.z)) + g * SUN * (s * ((same ? .55f : .12f) * fabsf(nl) + .16f * hair)) + trans * SUN * (s * (same ? 0.f : .55f) * fabsf(nl)); V hv = norm(L + vd); F sp = powf(sqrtf(max(0.f, 1 - powf(dot(tan_, hv), 2))), 60); c = c + SUN * (.05f * sp * s); c = mix(HOR, c, expf(-b.p[q].y / 95));
            V sd = b.side; F fw = b.w[q], px = .42f * b.p[q].y / f; if (fw < px) fw = px; for (int e = 0; e < 2; e++) { V p = b.p[q] + sd * (fw * (e ? 1 : -1)); v[q * 2 + e] = {PW * .5f + p.x / p.y * f, hor * SS - (p.z - eye.z) / p.y * f, p.y, c * (e ? 1.06f : .90f), 0}; } if (fabsf(v[q * 2].x - v[q * 2 + 1].x) + fabsf(v[q * 2].y - v[q * 2 + 1].y) < .9f) v[q * 2 + 1].x = v[q * 2].x + .9f; }
        for (int q = 0; q < 16; q++) { auto &A = v[q], &C = v[q + 1], &D = v[q + 2]; tri(A, C, D, PW, PH, [&](int x, int y, F i, F j, F k) { F d = i * A.z + j * C.z + k * D.z; Px &o = P[(size_t)y * PW + x]; if (d < o.z) { V c = A.c * i + C.c * j + D.c * k; o = {c.x, c.y, c.z, d, 1}; } }, y0, y1); } } }
    vector<F> R((size_t)W * H * 5);
#pragma omp parallel for
    for (int y = 0; y < H; y++) for (int x = 0; x < W; x++) { F r = 0, g = 0, b = 0, z = 0, on = 0; for (int j = 0; j < SS; j++) for (int i = 0; i < SS; i++) { Px &o = P[(size_t)(y * SS + j) * PW + x * SS + i]; r += min(o.r, 3.f); g += min(o.g, 3.f); b += min(o.b, 3.f); z += 1 / max(o.z, .1f); on += o.on; } F k = 1.f / (SS * SS); F *q = &R[((size_t)y * W + x) * 5]; q[4] = on * k; q[0] = r * k; q[1] = g * k; q[2] = b * k; q[3] = z * k; }
    FILE *fo = fopen(out, "wb"); fwrite(R.data(), 4, R.size(), fo); fclose(fo);
}
