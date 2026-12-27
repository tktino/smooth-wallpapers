#!/usr/bin/env python3
"""The studio without Metal: studio_cpp.py <source.metal> <jobs.json>. Does what studio.swift does.

The source stays as it is. metal.h gives C++ the words of Metal, and translate() changes what C++ writes differently.
It runs on the processor with g++."""
import ctypes, hashlib, json, os, pathlib, re, subprocess, sys, time
import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
F, STEP = np.float32, 4

LOOPS = """
namespace mtl {
extern "C" void run_trace(float *s, float *a, float *n, const float *u, int w, int rows) {
    #pragma omp parallel for schedule(dynamic, 1)
    for (int y = 0; y < rows; y++) for (int x = 0; x < w; x++) trace((float4 *) s, (float4 *) a, (float4 *) n, u, uint2(x, y)); }
extern "C" void run_calm(float *a, float *b, float *c, float *n, const float *u, int w, int h) {
    #pragma omp parallel for schedule(dynamic, 4)
    for (int y = 0; y < h; y++) for (int x = 0; x < w; x++) calm((float4 *) a, (float4 *) b, (float4 *) c, (float4 *) n, u, uint2(x, y)); }
}
"""


def translate(t):
    t = re.sub(r"//[^\n]*", "", t).replace("#include <metal_stdlib>", '#include "metal.h"').replace("using namespace metal;", "namespace mtl {")
    t = re.sub(r"\[\[[^\]]*\]\]", "", t)
    t = re.sub(r"\bkernel void\b", "static inline void", t)
    t = re.sub(r"\bdevice \b|\bthread \b", "", t)
    t = re.sub(r"\bconstant \b", "const ", t)
    t = re.sub(r"\.([xyz]{2,3})\b(?!\s*\()", r".\1()", t)        # p.xz is a function here
    t = re.sub(r"(?<![\w.])((?:\d+\.\d*|\.\d+)(?:[eE][-+]?\d+)?|\d+[eE][-+]?\d+)(?![\w.])", r"\1f", t)   # numbers are float, not double
    return t + "\n}\n"


class Processor:
    def __init__(self, src, to):
        text = translate(src) + LOOPS
        lib = to / f"room-{hashlib.sha256((text + (HERE / 'metal.h').read_text()).encode()).hexdigest()[:16]}.so"
        if not lib.exists():
            c = lib.with_suffix(".cpp")
            c.write_text(text)
            r = subprocess.run(["g++", "-std=c++17", "-O3", "-march=native", "-ffast-math", "-fopenmp", "-shared", "-fPIC", "-w", f"-I{HERE}", str(c), "-o", str(lib)], capture_output=True, text=True)
            if r.returncode:
                sys.exit(r.stderr[:3000])
        self.l = ctypes.CDLL(str(lib))

    def run(self, w, h, spp, u, passes):
        b = [np.zeros((h * w, 4), F) for _ in range(4)]
        p = lambda a: a.ctypes.data_as(ctypes.c_void_p)
        u = np.array(u, F)
        for k in range(spp // STEP):
            u[[0, 1, 2, 3, 62]] = w, h, k, STEP, 0
            self.l.run_trace(p(b[0]), p(b[1]), p(b[2]), p(u), w, h)
        ready(b)
        for k in range(passes):
            v = np.array(calm_numbers(w, h, k), F)
            self.l.run_calm(p(b[0]), p(b[3]), p(b[1]), p(b[2]), p(v), w, h)
            b[0], b[3] = b[3], b[0]
        return b


def ready(b):
    """Means, and light without the color of things, so that patterns stay sharp."""
    k = np.maximum(b[0][:, 3:4], 1)
    b[1] /= k; b[2] /= k
    b[0][:, :3] /= k * (b[1][:, :3] + F(.03))
    b[0][:, 3:4] /= k


def calm_numbers(w, h, k):
    return [w, h, 1 << k, .55 / 1.6 ** k]


def main():
    src, jobs = pathlib.Path(sys.argv[1]), json.loads(pathlib.Path(sys.argv[2]).read_text())
    m = Processor(src.read_text(), src.parent)
    for j in jobs:
        t = time.time()
        b = m.run(j["w"], j["h"], j["spp"], j["u"], j.get("calm", 4))
        out = np.concatenate([b[0][:, :3] * (b[1][:, :3] + F(.03)), b[1][:, 3:4]], 1)
        out.astype(F).tofile(j["out"])
        if j.get("depth"):
            b[2][:, 3].astype(F).tofile(j["depth"])
        print(j["out"], f"{time.time() - t:.1f} s", flush=True)


if __name__ == "__main__":
    main()
