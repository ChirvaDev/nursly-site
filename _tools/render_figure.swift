// Renders the #f element of a local HTML file to PNG at 2x. Used by make_figures.py.
// Usage: swift render_figure.swift <in.html> <out.png> <read-access-root>
import AppKit
import WebKit

let args = CommandLine.arguments
let input = URL(fileURLWithPath: args[1]), output = URL(fileURLWithPath: args[2]), root = URL(fileURLWithPath: args[3])

class Renderer: NSObject, WKNavigationDelegate {
  func webView(_ v: WKWebView, didFinish n: WKNavigation!) {
    DispatchQueue.main.asyncAfter(deadline: .now() + 0.6) {
      v.evaluateJavaScript("(() => { const r = document.getElementById('f').getBoundingClientRect(); return [r.x, r.y, r.width, r.height]; })()") { res, _ in
        let r = (res as! [Double]).map { CGFloat($0) }
        v.setFrameSize(NSSize(width: max(r[2] + r[0], 700), height: r[3] + r[1]))
        DispatchQueue.main.asyncAfter(deadline: .now() + 0.3) {
          let cfg = WKSnapshotConfiguration()
          cfg.rect = CGRect(x: r[0], y: r[1], width: r[2], height: r[3])
          v.takeSnapshot(with: cfg) { img, err in
            guard let img = img, let tiff = img.tiffRepresentation, let rep = NSBitmapImageRep(data: tiff) else { print(err ?? "snapshot failed"); exit(1) }
            try! rep.representation(using: .png, properties: [:])!.write(to: output)
            exit(0)
          }
        }
      }
    }
  }
}

let app = NSApplication.shared
let win = NSWindow(contentRect: CGRect(x: 0, y: 0, width: 700, height: 1600), styleMask: [.borderless], backing: .buffered, defer: false)
let view = WKWebView(frame: CGRect(x: 0, y: 0, width: 700, height: 1600))
win.contentView = view
let renderer = Renderer()
view.navigationDelegate = renderer
view.loadFileURL(input, allowingReadAccessTo: root)
app.run()
