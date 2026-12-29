#!/usr/bin/env python3
"""The studio without Metal: studio_cpp.py <source.metal> <jobs.json>. Does what studio.swift does.

The source stays as it is. metal.h gives C++ the words of Metal, and translate() changes what C++ writes differently.
It runs on an NVIDIA card when the package nvidia-cuda-nvrtc is there, else on the processor with g++. STUDIO_ON=processor or card
decides it, STUDIO_CARD=<number> takes one card; without it the one with the most free memory. Needs about 250 MB there."""
import ctypes, hashlib, importlib.metadata, json, os, pathlib, re, subprocess, sys, time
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

KERNELS = """
namespace mtl {
extern "C" __global__ void run_trace(float4 *s, float4 *a, float4 *n, const float *u) { \n    uint2 g(blockIdx.x * blockDim.x + threadIdx.x, blockIdx.y * blockDim.y + threadIdx.y); if (g.x < uint(u[0])) trace(s, a, n, u, g); }
extern "C" __global__ void run_calm(float4 *a, float4 *b, float4 *c, float4 *n, const float *u) {
    uint2 g(blockIdx.x * blockDim.x + threadIdx.x, blockIdx.y * blockDim.y + threadIdx.y); if (g.x < uint(u[0]) && g.y < uint(u[1])) calm(a, b, c, n, u, g); }
}
"""


def translate(t):
    t = re.sub(r"//[^\n]*", "", t).replace("#include <metal_stdlib>", '#include "metal.h"').replace("using namespace metal;", "namespace mtl {")
    t = re.sub(r"\[\[[^\]]*\]\]", "", t)
    t = re.sub(r"\bkernel void\b", "static inline void", t)
    t = re.sub(r"\bdevice \b|\bthread \b", "", t)
    t = t.replace("constant float PI", "constexpr float PI")
    t = re.sub(r"\bconstant \b", "const ", t)
    if lost := re.findall(r"\b\w+\.[xyz]{2,3}\s*[-+*/]?=(?!=)[^;]*;", t):   # p.xy() is only a copy here: the new value would be lost without a word
        raise SystemExit("this renderer cannot write to a part of a point, build the point whole:\n  " + "\n  ".join(lost))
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


class Card:
    """The driver of the card and NVIDIA's compiler, called without anything between."""
    def __init__(self, src, to):
        self.c = ctypes.CDLL("libcuda.so.1")
        self.do("cuInit", 0)
        n = ctypes.c_int()
        self.do("cuDeviceGetCount", ctypes.byref(n))
        best, want = (-1, None), os.environ.get("STUDIO_CARD")
        for i in range(n.value) if want is None else [int(want)]:
            d, x = ctypes.c_int(), ctypes.c_void_p()
            self.do("cuDeviceGet", ctypes.byref(d), i)
            self.do("cuCtxCreate_v2", ctypes.byref(x), 4, d)     # 4: wait without keeping the processor busy
            free, all_ = ctypes.c_size_t(), ctypes.c_size_t()
            self.do("cuMemGetInfo_v2", ctypes.byref(free), ctypes.byref(all_))
            if free.value > best[0]:
                if best[1]:
                    self.do("cuCtxDestroy_v2", best[1][1])
                best = free.value, (d, x)
            else:
                self.do("cuCtxDestroy_v2", x)
        d, x = best[1]
        self.do("cuCtxSetCurrent", x)
        a, b = ctypes.c_int(), ctypes.c_int()
        self.do("cuDeviceGetAttribute", ctypes.byref(a), 75, d)  # compute capability, 8 and 6 for example
        self.do("cuDeviceGetAttribute", ctypes.byref(b), 76, d)
        code = self.compile(translate(src) + KERNELS, f"{a.value}{b.value}", to)
        m = ctypes.c_void_p()
        self.do("cuModuleLoadData", ctypes.byref(m), code)
        self.f = {}
        for k in ("run_trace", "run_calm"):
            self.f[k] = ctypes.c_void_p()
            self.do("cuModuleGetFunction", ctypes.byref(self.f[k]), m, k.encode())

    def do(self, name, *a):
        e = getattr(self.c, name)(*a)
        if e:
            s = ctypes.c_char_p()
            self.c.cuGetErrorString(e, ctypes.byref(s))
            raise RuntimeError(f"{name}: {(s.value or b'?').decode()}")

    def compile(self, text, arch, to):
        head = (HERE / "metal.h").read_text()
        kept = to / f"room-{arch}-{hashlib.sha256((text + head).encode()).hexdigest()[:16]}.cubin"
        if kept.exists():
            return kept.read_bytes()
        r = ctypes.CDLL(str(compiler()))
        p = ctypes.c_void_p()
        one = lambda s: (ctypes.c_char_p * 1)(s.encode())
        r.nvrtcCreateProgram(ctypes.byref(p), text.encode(), b"room.cu", 1, one(head), one("metal.h"))
        o = [b"--gpu-architecture=sm_" + arch.encode(), b"--std=c++17", b"-default-device", b"--use_fast_math", b"--disable-warnings"]
        e = r.nvrtcCompileProgram(p, len(o), (ctypes.c_char_p * len(o))(*o))
        n = ctypes.c_size_t()
        if e:
            r.nvrtcGetProgramLogSize(p, ctypes.byref(n))
            log = ctypes.create_string_buffer(n.value)
            r.nvrtcGetProgramLog(p, log)
            sys.exit(log.value.decode()[:3000])
        r.nvrtcGetCUBINSize(p, ctypes.byref(n))
        b = ctypes.create_string_buffer(n.value)
        r.nvrtcGetCUBIN(p, b)
        kept.write_bytes(b.raw)
        return b.raw

    def go(self, name, w, h, *at):
        v = [ctypes.c_uint64(p.value) for p in at]
        a = (ctypes.c_void_p * len(v))(*[ctypes.addressof(p) for p in v])
        self.do("cuLaunchKernel", self.f[name], (w + 7) // 8, (h + 7) // 8, 1, 8, 8, 1, 0, None, a, None)
        self.do("cuCtxSynchronize")

    def run(self, w, h, spp, u, passes):
        size = w * h * 16
        host = [np.zeros((h * w, 4), F) for _ in range(4)]
        at = [ctypes.c_uint64() for _ in range(5)]
        up = lambda p, a: self.do("cuMemcpyHtoD_v2", p, a.ctypes.data_as(ctypes.c_void_p), ctypes.c_size_t(a.nbytes))
        down = lambda a, p: self.do("cuMemcpyDtoH_v2", a.ctypes.data_as(ctypes.c_void_p), p, ctypes.c_size_t(a.nbytes))
        try:
            for p in at:
                self.do("cuMemAlloc_v2", ctypes.byref(p), ctypes.c_size_t(size if p is not at[4] else 256))
            for p in at[:4]:
                self.do("cuMemsetD32_v2", p, 0, ctypes.c_size_t(size // 4))
            u = np.array(u, F)
            for k in range(spp // STEP):
                u[[0, 1, 2, 3, 62]] = w, h, k, STEP, 0
                up(at[4], u)
                self.go("run_trace", w, h, *at[:3], at[4])
            for a, p in zip(host[:3], at):
                down(a, p)
            ready(host)
            for a, p in zip(host[:3], at):
                up(p, a)
            for k in range(passes):
                up(at[4], np.array(calm_numbers(w, h, k), F))
                self.go("run_calm", w, h, at[0], at[3], at[1], at[2], at[4])
                at[0], at[3] = at[3], at[0]
            down(host[0], at[0])
        finally:
            for p in at:
                if p.value:
                    self.do("cuMemFree_v2", p)
        return host


def compiler():
    """NVIDIA's library, if somebody installed it."""
    try:
        d = importlib.metadata.distribution("nvidia-cuda-nvrtc")
    except importlib.metadata.PackageNotFoundError:
        return None
    return next((p for p in map(d.locate_file, d.files) if re.match(r"libnvrtc\.so", pathlib.Path(p).name)), None)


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
    on = os.environ.get("STUDIO_ON") or ("card" if compiler() else "processor")
    m = (Card if on == "card" else Processor)(src.read_text(), src.parent)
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
