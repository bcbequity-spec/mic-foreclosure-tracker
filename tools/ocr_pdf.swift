// OCR a scanned PDF with macOS Vision. Usage: swift ocr_pdf.swift <file.pdf> [maxPages]
// Prints the recognized text, page by page. No installs needed on a Mac.
import Foundation
import PDFKit
import Vision
import AppKit

let args = CommandLine.arguments
guard args.count >= 2, let doc = PDFDocument(url: URL(fileURLWithPath: args[1])) else {
    FileHandle.standardError.write("usage: ocr_pdf.swift <file.pdf> [maxPages]\n".data(using: .utf8)!)
    exit(1)
}
let maxPages = args.count >= 3 ? Int(args[2]) ?? doc.pageCount : doc.pageCount

for i in 0..<min(doc.pageCount, maxPages) {
    guard let page = doc.page(at: i) else { continue }
    let bounds = page.bounds(for: .mediaBox)
    let scale: CGFloat = 2.5
    let size = NSSize(width: bounds.width * scale, height: bounds.height * scale)
    let image = page.thumbnail(of: size, for: .mediaBox)
    guard let cg = image.cgImage(forProposedRect: nil, context: nil, hints: nil) else { continue }
    let req = VNRecognizeTextRequest()
    req.recognitionLevel = .accurate
    req.usesLanguageCorrection = true
    try? VNImageRequestHandler(cgImage: cg, options: [:]).perform([req])
    let lines = (req.results ?? []).compactMap { $0.topCandidates(1).first?.string }
    print("=== PAGE \(i + 1) ===")
    print(lines.joined(separator: "\n"))
}
