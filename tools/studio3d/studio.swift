// Runs studio.metal. studio <source.metal> <jobs.json>: every job has w, h, spp, u (numbers for the shader) and out.
import Foundation
import Metal
let dev = MTLCreateSystemDefaultDevice()!, q = dev.makeCommandQueue()!
let src = try String(contentsOfFile: CommandLine.arguments[1], encoding: .utf8)
let opt = MTLCompileOptions(); opt.mathMode = .fast
let lib: MTLLibrary
do { lib = try dev.makeLibrary(source: src, options: opt) } catch { print("\(error)".prefix(3000)); exit(1) }
let trace = try dev.makeComputePipelineState(function: lib.makeFunction(name: "trace")!), calm = try dev.makeComputePipelineState(function: lib.makeFunction(name: "calm")!)
let jobs = try JSONSerialization.jsonObject(with: Data(contentsOf: URL(fileURLWithPath: CommandLine.arguments[2]))) as! [[String: Any]]
for j in jobs {
    let w = j["w"] as! Int, h = j["h"] as! Int, spp = j["spp"] as! Int, n = w * h
    var u = (j["u"] as! [NSNumber]).map { $0.floatValue }
    let b = (0..<4).map { _ in dev.makeBuffer(length: n * 16, options: .storageModeShared)! }
    for x in b { memset(x.contents(), 0, n * 16) }
    let t0 = Date(), step = 4, rows = max(64, min(h, 700_000 / w))
    for p in 0..<(spp / step) {
        var y = 0
        while y < h {                                              // short pieces, so that the screen of the Mac stays smooth
            u[0] = Float(w); u[1] = Float(h); u[2] = Float(p); u[3] = Float(step); u[62] = Float(y)
            let c = q.makeCommandBuffer()!, e = c.makeComputeCommandEncoder()!
            e.setComputePipelineState(trace); for i in 0..<3 { e.setBuffer(b[i], offset: 0, index: i) }
            e.setBytes(u, length: u.count * 4, index: 3)
            e.dispatchThreads(MTLSize(width: w, height: min(rows, h - y), depth: 1), threadsPerThreadgroup: MTLSize(width: 8, height: 8, depth: 1))
            e.endEncoding(); c.commit(); c.waitUntilCompleted()
            if let x = c.error { print("GPU", x); exit(1) }
            y += rows
        }
    }
    let f = b.map { $0.contents().bindMemory(to: SIMD4<Float>.self, capacity: n) }
    for i in 0..<n {
        let k = max(f[0][i].w, 1); f[1][i] /= k; f[2][i] /= k
        let a = f[1][i] + SIMD4<Float>(repeating: 0.03); f[0][i] = f[0][i] / k / SIMD4<Float>(a.x, a.y, a.z, 1)
    }
    let passes = j["calm"] as? Int ?? 4
    for p in 0..<passes {
        let c = q.makeCommandBuffer()!, e = c.makeComputeCommandEncoder()!; e.setComputePipelineState(calm)
        e.setBuffer(p % 2 == 0 ? b[0] : b[3], offset: 0, index: 0); e.setBuffer(p % 2 == 0 ? b[3] : b[0], offset: 0, index: 1); e.setBuffer(b[1], offset: 0, index: 2); e.setBuffer(b[2], offset: 0, index: 3)
        let v: [Float] = [Float(w), Float(h), Float(1 << p), Float(0.55 / pow(1.6, Double(p)))]; e.setBytes(v, length: 16, index: 4)
        e.dispatchThreads(MTLSize(width: w, height: h, depth: 1), threadsPerThreadgroup: MTLSize(width: 8, height: 8, depth: 1)); e.endEncoding(); c.commit(); c.waitUntilCompleted()
    }
    let r = passes % 2 == 0 ? f[0] : f[3]
    for i in 0..<n { let a = f[1][i] + SIMD4<Float>(repeating: 0.03); r[i] = r[i] * SIMD4<Float>(a.x, a.y, a.z, 0); r[i].w = f[1][i].w; f[1][i] = SIMD4<Float>(r[i].x, r[i].y, r[i].z, r[i].w) }
    try Data(bytes: b[1].contents(), count: n * 16).write(to: URL(fileURLWithPath: j["out"] as! String))
    if let d = j["depth"] as? String { try (0..<n).map { f[2][$0].w }.withUnsafeBytes { try Data($0).write(to: URL(fileURLWithPath: d)) } }
    print(j["out"] as! String, String(format: "%.1f s", Date().timeIntervalSince(t0)))
}
