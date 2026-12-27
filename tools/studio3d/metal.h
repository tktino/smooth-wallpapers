// The words of Metal that studio.metal and the rooms use, for C++: g++ and CUDA. studio_cpp.py translates the rest.
#pragma once
#ifndef __CUDACC__
#include <math.h>
#include <string.h>
#endif
typedef unsigned int uint;
namespace mtl {
#define F1(n, c) inline float n(float x) { return c(x); }
F1(sin, sinf) F1(cos, cosf) F1(exp, expf) F1(sqrt, sqrtf) F1(floor, floorf) F1(round, roundf) F1(abs, fabsf)
inline float pow(float a, float b) { return powf(a, b); }
inline float atan2(float a, float b) { return atan2f(a, b); }
inline int abs(int x) { return x < 0 ? -x : x; }
inline float fract(float x) { return x - floorf(x); }
#define M2(n, op) inline float n(float a, float b) { return a op b ? a : b; } inline int n(int a, int b) { return a op b ? a : b; } \
    inline float n(float a, int b) { return n(a, float(b)); } inline float n(int a, float b) { return n(float(a), b); }
M2(min, <) M2(max, >)
inline float clamp(float x, float a, float b) { return min(max(x, a), b); }
inline float mix(float a, float b, float t) { return a + (b - a) * t; }
inline float step(float e, float x) { return x < e ? 0.f : 1.f; }
inline float smoothstep(float a, float b, float x) { float t = clamp((x - a) / (b - a), 0.f, 1.f); return t * t * (3.f - 2.f * t); }
inline float sign(float x) { return x > 0 ? 1.f : x < 0 ? -1.f : 0.f; }

struct float2 { float x, y; float2(float a = 0) : x(a), y(a) {} float2(float a, float b) : x(a), y(b) {}
    float2 yx() const { return float2(y, x); } float &operator[](int i) { return i ? y : x; } };
struct uint2 { uint x, y; uint2(uint a, uint b) : x(a), y(b) {} };
struct int2 { int x, y; int2(int a, int b) : x(a), y(b) {} explicit int2(uint2 g) : x(int(g.x)), y(int(g.y)) {} };
inline int2 operator+(int2 a, int2 b) { return int2(a.x + b.x, a.y + b.y); }
inline int2 operator*(int2 a, int b) { return int2(a.x * b, a.y * b); }
struct bool3 { bool x, y, z; };
struct float3 { float x, y, z; float3(float a = 0) : x(a), y(a), z(a) {} float3(float a, float b, float c) : x(a), y(b), z(c) {}
    float3(float2 a, float b) : x(a.x), y(a.y), z(b) {} float3(float a, float2 b) : x(a), y(b.x), z(b.y) {}
#define S2(a, b) float2 a##b() const { return float2(a, b); }
    S2(x, y) S2(x, z) S2(y, x) S2(y, z) S2(z, x) S2(z, y)
#define S3(a, b, c) float3 a##b##c() const { return float3(a, b, c); }
    S3(x, y, z) S3(x, z, y) S3(y, x, z) S3(y, z, x) S3(z, x, y) S3(z, y, x)
    float &operator[](int i) { return i == 0 ? x : i == 1 ? y : z; } float operator[](int i) const { return i == 0 ? x : i == 1 ? y : z; } };
struct int3 { int x, y, z; explicit int3(float3 a) : x(int(a.x)), y(int(a.y)), z(int(a.z)) {} };
struct float4 { float x, y, z, w; float4(float a = 0) : x(a), y(a), z(a), w(a) {} float4(float a, float b, float c, float d) : x(a), y(b), z(c), w(d) {}
    float4(float3 a, float b) : x(a.x), y(a.y), z(a.z), w(b) {} float3 xyz() const { return float3(x, y, z); } };
#define OP(o) \
    inline float2 operator o(float2 a, float2 b) { return float2(a.x o b.x, a.y o b.y); } inline float2 &operator o##=(float2 &a, float2 b) { return a = a o b; } \
    inline float3 operator o(float3 a, float3 b) { return float3(a.x o b.x, a.y o b.y, a.z o b.z); } inline float3 &operator o##=(float3 &a, float3 b) { return a = a o b; } \
    inline float2 operator o(float2 a, float b) { return a o float2(b); } inline float2 operator o(float a, float2 b) { return float2(a) o b; } \
    inline float3 operator o(float3 a, float b) { return a o float3(b); } inline float3 operator o(float a, float3 b) { return float3(a) o b; }
OP(+) OP(-) OP(*) OP(/)
inline float2 operator-(float2 a) { return float2(-a.x, -a.y); }
inline float3 operator-(float3 a) { return float3(-a.x, -a.y, -a.z); }
inline float4 &operator+=(float4 &a, float4 b) { a.x += b.x; a.y += b.y; a.z += b.z; a.w += b.w; return a; }
#define EACH(n) inline float2 n(float2 a) { return float2(n(a.x), n(a.y)); } inline float3 n(float3 a) { return float3(n(a.x), n(a.y), n(a.z)); }
EACH(abs) EACH(floor) EACH(fract) EACH(sin) EACH(cos) EACH(round) EACH(sqrt) EACH(exp)
#define TWO(n) inline float2 n(float2 a, float2 b) { return float2(n(a.x, b.x), n(a.y, b.y)); } inline float3 n(float3 a, float3 b) { return float3(n(a.x, b.x), n(a.y, b.y), n(a.z, b.z)); } \
    inline float2 n(float2 a, float b) { return n(a, float2(b)); } inline float3 n(float3 a, float b) { return n(a, float3(b)); }
TWO(min) TWO(max) TWO(pow)
inline float2 clamp(float2 x, float2 a, float2 b) { return min(max(x, a), b); }
inline float3 clamp(float3 x, float3 a, float3 b) { return min(max(x, a), b); }
inline float2 mix(float2 a, float2 b, float t) { return a + (b - a) * t; }
inline float3 mix(float3 a, float3 b, float t) { return a + (b - a) * t; }
inline float3 mix(float3 a, float3 b, float3 t) { return a + (b - a) * t; }
inline bool3 operator>(float3 a, float b) { return {a.x > b, a.y > b, a.z > b}; }
inline bool3 operator==(float3 a, float b) { return {a.x == b, a.y == b, a.z == b}; }
inline bool any(bool3 a) { return a.x || a.y || a.z; }
inline bool all(bool3 a) { return a.x && a.y && a.z; }
inline bool nan1(float x) { uint i;                                // looks at the bits: fast math leaves isnan out
#ifdef __CUDACC__
    i = __float_as_uint(x);
#else
    memcpy(&i, &x, 4);
#endif
    return (i & 0x7fffffffu) > 0x7f800000u; }
inline bool3 isnan(float3 a) { return {nan1(a.x), nan1(a.y), nan1(a.z)}; }
inline float dot(float2 a, float2 b) { return a.x * b.x + a.y * b.y; }
inline float dot(float3 a, float3 b) { return a.x * b.x + a.y * b.y + a.z * b.z; }
inline float length_squared(float3 a) { return dot(a, a); }
inline float length(float2 a) { return sqrt(dot(a, a)); }
inline float length(float3 a) { return sqrt(dot(a, a)); }
inline float2 normalize(float2 a) { return a / length(a); }
inline float3 normalize(float3 a) { return a / length(a); }
inline float3 cross(float3 a, float3 b) { return float3(a.y * b.z - a.z * b.y, a.z * b.x - a.x * b.z, a.x * b.y - a.y * b.x); }
inline float3 reflect(float3 i, float3 n) { return i - 2.f * dot(n, i) * n; }
inline float3 refract(float3 i, float3 n, float eta) { float d = dot(n, i), k = 1.f - eta * eta * (1.f - d * d); return k < 0 ? float3(0.f) : eta * i - (eta * d + sqrt(k)) * n; }
}
