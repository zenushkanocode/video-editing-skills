// Per-frame gaze readout with Apple Vision (no installs). Build once:
//   swiftc -O gaze.swift -o gaze
// Usage: gaze <frames_dir> > gaze.csv      (frames named f000001.jpg ... in time order)
// CSV: file,face,yaw,pitch,roll,pupil_x,pupil_y
//   pupil_x / pupil_y = pupil position inside the eye contour box, 0..1, averaged over both eyes
//   (0.5/0.5 = centred; looking sideways moves pupil_x, looking down at a laptop moves pupil_y and pitch)
import Foundation
import Vision
import AppKit

let dir = CommandLine.arguments[1]
let files = try! FileManager.default.contentsOfDirectory(atPath: dir).filter { $0.hasSuffix(".jpg") }.sorted()
print("file,face,yaw,pitch,roll,pupil_x,pupil_y,bx,by,bw,bh,open")

func ratio(_ pupil: VNFaceLandmarkRegion2D?, _ eye: VNFaceLandmarkRegion2D?) -> (Double, Double)? {
    guard let p = pupil?.normalizedPoints.first, let e = eye?.normalizedPoints, e.count > 2 else { return nil }
    let xs = e.map { Double($0.x) }, ys = e.map { Double($0.y) }
    let w = xs.max()! - xs.min()!, h = ys.max()! - ys.min()!
    guard w > 0, h > 0 else { return nil }
    return ((Double(p.x) - xs.min()!) / w, (Double(p.y) - ys.min()!) / h)
}

for f in files {
    autoreleasepool {
        let url = URL(fileURLWithPath: dir).appendingPathComponent(f)
        let req = VNDetectFaceLandmarksRequest()
        let h = VNImageRequestHandler(url: url, options: [:])
        try? h.perform([req])
        guard let face = (req.results ?? []).max(by: { $0.boundingBox.width < $1.boundingBox.width }) else {
            print("\(f),0,,,,,,,,,,"); return
        }
        let yaw = face.yaw?.doubleValue ?? .nan, pitch = face.pitch?.doubleValue ?? .nan, roll = face.roll?.doubleValue ?? .nan
        var px = Double.nan, py = Double.nan, op = Double.nan
        func openness(_ e: VNFaceLandmarkRegion2D?) -> Double? {
            guard let pts = e?.pointsInImage(imageSize: CGSize(width: 1000, height: 1000)), pts.count > 2 else { return nil }
            let xs = pts.map { Double($0.x) }, ys = pts.map { Double($0.y) }
            let w = xs.max()! - xs.min()!
            return w > 0 ? (ys.max()! - ys.min()!) / w : nil
        }
        if let lm = face.landmarks {
            let r = [ratio(lm.leftPupil, lm.leftEye), ratio(lm.rightPupil, lm.rightEye)].compactMap { $0 }
            if !r.isEmpty { px = r.map { $0.0 }.reduce(0, +) / Double(r.count); py = r.map { $0.1 }.reduce(0, +) / Double(r.count) }
            let o = [openness(lm.leftEye), openness(lm.rightEye)].compactMap { $0 }
            if !o.isEmpty { op = o.reduce(0, +) / Double(o.count) }
        }
        let bb = face.boundingBox
        print(String(format: "%@,1,%.4f,%.4f,%.4f,%.4f,%.4f,%.4f,%.4f,%.4f,%.4f,%.4f", f, yaw * 57.2958, pitch * 57.2958, roll * 57.2958, px, py, bb.origin.x, bb.origin.y, bb.width, bb.height, op))
    }
}
