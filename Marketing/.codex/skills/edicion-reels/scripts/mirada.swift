// Reads JPEG frames (name = milliseconds) and prints, per frame, head pitch and eye-opening metrics
// using Apple Vision face landmarks. Usage: mirada <frames_dir>
import Foundation
import Vision
import ImageIO

func cgImage(_ url: URL) -> CGImage? {
    guard let src = CGImageSourceCreateWithURL(url as CFURL, nil) else { return nil }
    return CGImageSourceCreateImageAtIndex(src, 0, nil)
}

func bounds(_ r: VNFaceLandmarkRegion2D?) -> (Double, Double, Double, Double)? {
    guard let pts = r?.normalizedPoints, !pts.isEmpty else { return nil }
    let xs = pts.map { Double($0.x) }, ys = pts.map { Double($0.y) }
    return (xs.min()!, xs.max()!, ys.min()!, ys.max()!)
}

let dir = URL(fileURLWithPath: CommandLine.arguments[1])
let files = try FileManager.default.contentsOfDirectory(at: dir, includingPropertiesForKeys: nil)
    .filter { $0.pathExtension == "jpg" }
    .sorted { $0.lastPathComponent < $1.lastPathComponent }
print("ms,cara,pitch,apertura,pupila")
for file in files {
    let ms = file.deletingPathExtension().lastPathComponent
    guard let img = cgImage(file) else { continue }
    let req = VNDetectFaceLandmarksRequest()
    try? VNImageRequestHandler(cgImage: img, options: [:]).perform([req])
    guard let face = req.results?.max(by: { $0.boundingBox.width < $1.boundingBox.width }) else {
        print("\(ms),0,,,"); continue
    }
    let pitch = face.pitch?.doubleValue ?? .nan
    var apertura = Double.nan, pupila = Double.nan
    if let l = bounds(face.landmarks?.leftEye), let r = bounds(face.landmarks?.rightEye) {
        // Eye height / width: drops when the lids follow the eyes down to read.
        apertura = ((l.3 - l.2) / max(l.1 - l.0, 1e-6) + (r.3 - r.2) / max(r.1 - r.0, 1e-6)) / 2
        if let lp = face.landmarks?.leftPupil?.normalizedPoints.first, let rp = face.landmarks?.rightPupil?.normalizedPoints.first {
            // Pupil height inside the eye box (0 = bottom, 1 = top).
            pupila = ((Double(lp.y) - l.2) / max(l.3 - l.2, 1e-6) + (Double(rp.y) - r.2) / max(r.3 - r.2, 1e-6)) / 2
        }
    }
    print(String(format: "%@,1,%.3f,%.3f,%.3f", ms, pitch, apertura, pupila))
}
