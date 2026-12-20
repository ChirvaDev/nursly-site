// Renders each page of a PDF to PNG for the template page previews.
// Usage: swift _tools/render_pdf_pages.swift <in.pdf> <out-prefix> [width=850]
// Writes <out-prefix>-1.png, <out-prefix>-2.png … Convert to .jpg/.webp with Pillow afterwards.
import AppKit
import PDFKit

let args = CommandLine.arguments
let doc = PDFDocument(url: URL(fileURLWithPath: args[1]))!
let width = args.count > 3 ? CGFloat(Double(args[3])!) : 850
for i in 0..<doc.pageCount {
  let page = doc.page(at: i)!
  let box = page.bounds(for: .mediaBox)
  let scale = width / box.width
  let size = NSSize(width: width, height: (box.height * scale).rounded())
  let rep = NSBitmapImageRep(bitmapDataPlanes: nil, pixelsWide: Int(size.width), pixelsHigh: Int(size.height), bitsPerSample: 8, samplesPerPixel: 4, hasAlpha: true, isPlanar: false, colorSpaceName: .deviceRGB, bytesPerRow: 0, bitsPerPixel: 0)!
  NSGraphicsContext.saveGraphicsState()
  let ctx = NSGraphicsContext(bitmapImageRep: rep)!
  NSGraphicsContext.current = ctx
  NSColor.white.setFill()
  NSRect(origin: .zero, size: size).fill()
  ctx.cgContext.scaleBy(x: scale, y: scale)
  page.draw(with: .mediaBox, to: ctx.cgContext)
  NSGraphicsContext.restoreGraphicsState()
  try! rep.representation(using: .png, properties: [:])!.write(to: URL(fileURLWithPath: "\(args[2])-\(i + 1).png"))
}
