import Foundation
import Vision
import AppKit
// uso: ocr imagem.png → JSON [{texto, x, y, w, h}] em pixels da imagem (origem no canto superior esquerdo)
let url = URL(fileURLWithPath: CommandLine.arguments[1])
guard let img = NSImage(contentsOf: url), let cg = img.cgImage(forProposedRect: nil, context: nil, hints: nil) else { exit(1) }
let W = Double(cg.width), H = Double(cg.height)
let req = VNRecognizeTextRequest()
req.recognitionLevel = .accurate
req.recognitionLanguages = ["pt-BR", "en-US"]
req.usesLanguageCorrection = true
try VNImageRequestHandler(cgImage: cg).perform([req])
var out: [[String: Any]] = []
for o in req.results ?? [] {
    guard let c = o.topCandidates(1).first else { continue }
    let b = o.boundingBox
    out.append(["texto": c.string, "x": b.minX * W, "y": (1 - b.maxY) * H, "w": b.width * W, "h": b.height * H])
}
print(String(data: try JSONSerialization.data(withJSONObject: out), encoding: .utf8)!)
