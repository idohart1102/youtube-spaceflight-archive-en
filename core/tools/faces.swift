// Dò mặt người trên ảnh tĩnh bằng Vision của macOS (không cần thư viện ngoài). plan_lint.py dùng để chặn khung Ken Burns cắt mất đầu.
// In mỗi ảnh một dòng JSON: {"file":..., "w":..., "h":..., "faces":[[x,y,w,h],...]} toạ độ 0..1, gốc TRÊN-TRÁI.
import Foundation
import Vision
import ImageIO

for path in CommandLine.arguments.dropFirst() {
    let url = URL(fileURLWithPath: path)
    guard let src = CGImageSourceCreateWithURL(url as CFURL, nil),
          let img = CGImageSourceCreateImageAtIndex(src, 0, nil) else {
        print("{\"file\":\"\(path)\",\"error\":\"không đọc được ảnh\"}")
        continue
    }
    let req = VNDetectFaceRectanglesRequest()
    let h = VNImageRequestHandler(cgImage: img, options: [:])
    var faces: [[Double]] = []
    do {
        try h.perform([req])
        for f in req.results ?? [] where f.confidence > 0.6 {
            let b = f.boundingBox
            faces.append([Double(b.minX), Double(1 - b.maxY), Double(b.width), Double(b.height)])
        }
    } catch {}
    let obj: [String: Any] = ["file": path, "w": img.width, "h": img.height, "faces": faces]
    let data = try! JSONSerialization.data(withJSONObject: obj)
    print(String(data: data, encoding: .utf8)!)
}
