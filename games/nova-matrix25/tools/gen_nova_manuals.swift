import Foundation
import AppKit
import CoreGraphics

// ============================================================================
// NOVA Series Official Manual Generator (Pure CoreGraphics + AppKit PDF)
// Outputs 4 A4 Portrait Booklets (4 pages each, zero external deps):
//   1. /Users/tk/Desktop/MSX-NOVA/NOVA_RUNE_MATRIX/docs/NOVA_RUNE_MATRIX_Manual_JP.pdf
//   2. /Users/tk/Desktop/MSX-NOVA/NOVA_RUNE_MATRIX/docs/NOVA_RUNE_MATRIX_Manual_EN.pdf
//   3. /Users/tk/Desktop/MSX-NOVA/NOVA_HITOFUDE/docs/NOVA_MATRIX_25_Manual_JP.pdf
//   4. /Users/tk/Desktop/MSX-NOVA/NOVA_HITOFUDE/docs/NOVA_MATRIX_25_Manual_EN.pdf
// ============================================================================

let pageW: CGFloat = 595.28
let pageH: CGFloat = 841.89
let mL: CGFloat = 34
let mR: CGFloat = 34
let cW: CGFloat = pageW - mL - mR

let rmDir = "/Users/tk/Desktop/MSX-NOVA/NOVA_RUNE_MATRIX"
let m25Dir = "/Users/tk/Desktop/MSX-NOVA/NOVA_HITOFUDE"
let rmShots = rmDir + "/assets_ref/screenshots"
let m25Shots = m25Dir + "/build"

// Series Color Palette
let cObsidian = NSColor(calibratedRed: 0.04, green: 0.06, blue: 0.10, alpha: 1.0)
let cDarkBlue = NSColor(calibratedRed: 0.09, green: 0.14, blue: 0.25, alpha: 1.0)
let cBlueRim  = NSColor(calibratedRed: 0.28, green: 0.42, blue: 0.72, alpha: 1.0)
let cCrimson  = NSColor(calibratedRed: 0.65, green: 0.09, blue: 0.14, alpha: 1.0)
let cCrimHi   = NSColor(calibratedRed: 0.78, green: 0.14, blue: 0.20, alpha: 1.0)
let cCrimLo   = NSColor(calibratedRed: 0.46, green: 0.05, blue: 0.09, alpha: 1.0)
let cGold     = NSColor(calibratedRed: 0.85, green: 0.72, blue: 0.32, alpha: 1.0)
let cGoldDark = NSColor(calibratedRed: 0.68, green: 0.52, blue: 0.12, alpha: 1.0)
let cCyan     = NSColor(calibratedRed: 0.26, green: 0.90, blue: 0.95, alpha: 1.0)
let cEmerald  = NSColor(calibratedRed: 0.14, green: 0.62, blue: 0.30, alpha: 1.0)
let cPaper    = NSColor(calibratedRed: 0.97, green: 0.98, blue: 0.99, alpha: 1.0)
let cCard     = NSColor.white
let cBorder   = NSColor(calibratedRed: 0.78, green: 0.83, blue: 0.89, alpha: 1.0)
let cRowAlt   = NSColor(calibratedRed: 0.94, green: 0.96, blue: 0.98, alpha: 1.0)
let cInk      = NSColor(calibratedRed: 0.09, green: 0.12, blue: 0.18, alpha: 1.0)
let cText     = NSColor(calibratedRed: 0.18, green: 0.24, blue: 0.33, alpha: 1.0)
let cMuted    = NSColor(calibratedRed: 0.42, green: 0.49, blue: 0.58, alpha: 1.0)
let cLightTxt = NSColor(calibratedRed: 0.82, green: 0.87, blue: 0.93, alpha: 1.0)
let cCallBg   = NSColor(calibratedRed: 0.996, green: 0.976, blue: 0.906, alpha: 1.0)
let cCallRim  = NSColor(calibratedRed: 0.88, green: 0.76, blue: 0.38, alpha: 1.0)

func fJP(_ sz: CGFloat, bold: Bool = false) -> NSFont {
    let n = bold ? "HiraginoSans-W6" : "HiraginoSans-W3"
    return NSFont(name: n, size: sz) ?? (bold ? NSFont.boldSystemFont(ofSize: sz) : NSFont.systemFont(ofSize: sz))
}
func fMono(_ sz: CGFloat, bold: Bool = false) -> NSFont {
    let n = bold ? "Menlo-Bold" : "Menlo-Regular"
    return NSFont(name: n, size: sz) ?? NSFont.monospacedSystemFont(ofSize: sz, weight: bold ? .bold : .regular)
}

func fillRect(_ x: CGFloat, _ y: CGFloat, _ w: CGFloat, _ h: CGFloat, _ fill: NSColor? = nil, stroke: NSColor? = nil, lw: CGFloat = 0.8, radius: CGFloat = 0) {
    let r = NSRect(x: x, y: pageH - y - h, width: w, height: h)
    let p = radius > 0 ? NSBezierPath(roundedRect: r, xRadius: radius, yRadius: radius) : NSBezierPath(rect: r)
    if let f = fill { f.setFill(); p.fill() }
    if let s = stroke { s.setStroke(); p.lineWidth = lw; p.stroke() }
}

func drawLine(_ x1: CGFloat, _ y1: CGFloat, _ x2: CGFloat, _ y2: CGFloat, color: NSColor, lw: CGFloat = 1.0) {
    let p = NSBezierPath()
    p.move(to: NSPoint(x: x1, y: pageH - y1))
    p.line(to: NSPoint(x: x2, y: pageH - y2))
    color.setStroke()
    p.lineWidth = lw
    p.stroke()
}

@discardableResult
func drawText(_ str: String, x: CGFloat, y: CGFloat, w: CGFloat, h: CGFloat, font: NSFont, color: NSColor, align: NSTextAlignment = .left, ls: CGFloat = 2.0) -> CGFloat {
    let para = NSMutableParagraphStyle()
    para.alignment = align
    para.lineSpacing = ls
    para.lineBreakMode = .byWordWrapping
    let attrs: [NSAttributedString.Key: Any] = [.font: font, .foregroundColor: color, .paragraphStyle: para]
    let astr = NSAttributedString(string: str, attributes: attrs)
    astr.draw(in: NSRect(x: x, y: pageH - y - h, width: w, height: h))
    let b = astr.boundingRect(with: NSSize(width: w, height: 1000), options: [.usesLineFragmentOrigin, .usesFontLeading])
    return ceil(b.height)
}

func drawPixelShot(_ path: String, x: CGFloat, y: CGFloat, w: CGFloat, h: CGFloat, caption: String? = nil, darkFrame: Bool = true) {
    let pad: CGFloat = 4
    let capH: CGFloat = caption != nil ? 13 : 0
    fillRect(x, y, w, h + capH, darkFrame ? NSColor(calibratedRed: 0.02, green: 0.03, blue: 0.06, alpha: 1.0) : cCard, stroke: darkFrame ? cBlueRim : cBorder, lw: 1.0, radius: 3)
    if let img = NSImage(contentsOfFile: path), let cg = img.cgImage(forProposedRect: nil, context: nil, hints: nil), let ctx = NSGraphicsContext.current?.cgContext {
        ctx.saveGState()
        ctx.interpolationQuality = .none
        let imgRect = CGRect(x: x + pad, y: pageH - (y + pad) - (h - pad * 2), width: w - pad * 2, height: h - pad * 2)
        ctx.draw(cg, in: imgRect)
        ctx.restoreGState()
    }
    if let cap = caption {
        drawText(cap, x: x + 2, y: y + h - 1, w: w - 4, h: 13, font: fJP(6.8, bold: true), color: cLightTxt, align: .center, ls: 0)
    }
}

var cachedBrandLogo: CGImage? = nil
var didLoadBrandLogo = false

func loadCroppedTransparentLogo() -> CGImage? {
    if didLoadBrandLogo { return cachedBrandLogo }
    didLoadBrandLogo = true
    for cand in [m25Dir + "/assets/BRAINCAT.jpeg", rmDir + "/assets_ref/BRAINCAT.jpeg"] {
        guard FileManager.default.fileExists(atPath: cand),
              let img = NSImage(contentsOfFile: cand),
              let cg = img.cgImage(forProposedRect: nil, context: nil, hints: nil) else { continue }
        let w = cg.width
        let h = cg.height
        var rgba = [UInt8](repeating: 0, count: w * h * 4)
        let cs = CGColorSpaceCreateDeviceRGB()
        guard let bctx = CGContext(data: &rgba, width: w, height: h, bitsPerComponent: 8, bytesPerRow: w * 4, space: cs, bitmapInfo: CGImageAlphaInfo.premultipliedLast.rawValue) else { continue }
        bctx.draw(cg, in: CGRect(x: 0, y: 0, width: w, height: h))

        // Detect tight bounding box of the red logo & convert near-black background to smooth alpha
        var minX = w, minY = h, maxX = 0, maxY = 0
        for py in 0..<h {
            let rowOff = py * w * 4
            for px in 0..<w {
                let idx = rowOff + px * 4
                let r = Int(rgba[idx])
                let g = Int(rgba[idx + 1])
                let b = Int(rgba[idx + 2])
                let peak = max(r, max(g, b))
                if peak > 38 {
                    if px < minX { minX = px }
                    if px > maxX { maxX = px }
                    if py < minY { minY = py }
                    if py > maxY { maxY = py }
                }
                // Soft key out dark charcoal/black background (peak <= 20 -> 0, peak >= 52 -> 255)
                if peak <= 22 {
                    rgba[idx] = 0; rgba[idx + 1] = 0; rgba[idx + 2] = 0; rgba[idx + 3] = 0
                } else if peak < 52 {
                    let a = CGFloat(peak - 22) / 30.0
                    let ua = UInt8(max(0, min(255, Int(a * 255.0))))
                    rgba[idx] = UInt8(min(255, Int(CGFloat(r) * a)))
                    rgba[idx + 1] = UInt8(min(255, Int(CGFloat(g) * a)))
                    rgba[idx + 2] = UInt8(min(255, Int(CGFloat(b) * a)))
                    rgba[idx + 3] = ua
                } else {
                    rgba[idx + 3] = 255
                }
            }
        }
        guard maxX > minX, maxY > minY else { continue }
        let pad = 12
        let cx0 = max(0, minX - pad)
        let cy0 = max(0, minY - pad)
        let cw = min(w - cx0, (maxX - minX + 1) + pad * 2)
        let ch = min(h - cy0, (maxY - minY + 1) + pad * 2)
        if let fullImg = bctx.makeImage(),
           let cropped = fullImg.cropping(to: CGRect(x: cx0, y: cy0, width: cw, height: ch)) {
            cachedBrandLogo = cropped
            return cropped
        }
    }
    return nil
}

func drawBrainCatalystLogo(x: CGFloat, y: CGFloat, scale: CGFloat) {
    if let logoCG = loadCroppedTransparentLogo(), let ctx = NSGraphicsContext.current?.cgContext {
        let targetH: CGFloat = 72 * scale
        let aspect = CGFloat(logoCG.width) / CGFloat(logoCG.height)
        let targetW = targetH * aspect
        let boxW: CGFloat = 148 * scale
        let drawX = x + (boxW - targetW) * 0.5
        let drawY = pageH - (y - 3 * scale) - targetH
        ctx.saveGState()
        ctx.interpolationQuality = .high
        ctx.draw(logoCG, in: CGRect(x: drawX, y: drawY, width: targetW, height: targetH))
        ctx.restoreGState()
        return
    }
    guard let ctx = NSGraphicsContext.current?.cgContext else { return }
    ctx.saveGState()
    // Draw faithful crimson flame-cat emblem + BRAIN CATALYST typography
    let boxW: CGFloat = 148 * scale
        let cx = x + boxW * 0.5
    let topY = pageH - y

    func pt(_ ox: CGFloat, _ oy: CGFloat) -> CGPoint {
        CGPoint(x: cx + ox * scale, y: topY - oy * scale)
    }

    // Outer flame mane wisps (dark crimson)
    let flameOut = NSBezierPath()
    flameOut.move(to: pt(5, 3))
    flameOut.curve(to: pt(17, 18), controlPoint1: pt(12, 8), controlPoint2: pt(19, 13))
    flameOut.curve(to: pt(26, 7), controlPoint1: pt(21, 14), controlPoint2: pt(24, 10))
    flameOut.curve(to: pt(19, 25), controlPoint1: pt(27, 15), controlPoint2: pt(24, 21))
    flameOut.curve(to: pt(29, 17), controlPoint1: pt(23, 23), controlPoint2: pt(27, 20))
    flameOut.curve(to: pt(15, 36), controlPoint1: pt(28, 26), controlPoint2: pt(23, 33))
    flameOut.curve(to: pt(-2, 43), controlPoint1: pt(11, 40), controlPoint2: pt(4, 42))
    flameOut.curve(to: pt(5, 32), controlPoint1: pt(1, 38), controlPoint2: pt(4, 35))
    flameOut.close()
    cCrimLo.setFill(); flameOut.fill()

    // Inner bright flame mane
    let flameIn = NSBezierPath()
    flameIn.move(to: pt(2, 6))
    flameIn.curve(to: pt(13, 20), controlPoint1: pt(9, 11), controlPoint2: pt(14, 15))
    flameIn.curve(to: pt(21, 11), controlPoint1: pt(16, 17), controlPoint2: pt(19, 14))
    flameIn.curve(to: pt(13, 29), controlPoint1: pt(21, 18), controlPoint2: pt(18, 25))
    flameIn.curve(to: pt(-1, 39), controlPoint1: pt(10, 34), controlPoint2: pt(4, 37))
    flameIn.close()
    cCrimHi.setFill(); flameIn.fill()

    // Pointed feline ears
    let earL = NSBezierPath()
    earL.move(to: pt(-13, 15)); earL.line(to: pt(-17, 3)); earL.line(to: pt(-6, 10)); earL.close()
    cCrimHi.setFill(); earL.fill()
    let earLIn = NSBezierPath()
    earLIn.move(to: pt(-13, 13)); earLIn.line(to: pt(-15, 6)); earLIn.line(to: pt(-9, 10)); earLIn.close()
    cObsidian.setFill(); earLIn.fill()

    let earR = NSBezierPath()
    earR.move(to: pt(-2, 10)); earR.line(to: pt(4, 1)); earR.line(to: pt(8, 14)); earR.close()
    cCrimHi.setFill(); earR.fill()
    let earRIn = NSBezierPath()
    earRIn.move(to: pt(0, 10)); earRIn.line(to: pt(3.5, 4)); earRIn.line(to: pt(6, 12)); earRIn.close()
    cObsidian.setFill(); earRIn.fill()

    // Feline head silhouette
    let head = NSBezierPath()
    head.move(to: pt(-15, 14))
    head.curve(to: pt(5, 12), controlPoint1: pt(-11, 9), controlPoint2: pt(-2, 8))
    head.curve(to: pt(10, 27), controlPoint1: pt(11, 15), controlPoint2: pt(13, 21))
    head.curve(to: pt(-4, 35), controlPoint1: pt(7, 33), controlPoint2: pt(1, 36))
    head.line(to: pt(-14, 31))
    head.line(to: pt(-19, 26))
    head.line(to: pt(-16, 23))
    head.line(to: pt(-21, 20))
    head.close()
    cCrimson.setFill(); head.fill()

    // Fierce eye slit & roaring mouth
    let eye = NSBezierPath()
    eye.move(to: pt(-14, 19)); eye.line(to: pt(-6, 17)); eye.line(to: pt(-2, 19)); eye.line(to: pt(-9, 21)); eye.close()
    cObsidian.setFill(); eye.fill()

    let mouth = NSBezierPath()
    mouth.move(to: pt(-18, 24)); mouth.line(to: pt(-4, 24)); mouth.line(to: pt(-8, 30)); mouth.line(to: pt(-15, 30)); mouth.close()
    cObsidian.setFill(); mouth.fill()

    // Fangs
    let fang1 = NSBezierPath()
    fang1.move(to: pt(-15, 24)); fang1.line(to: pt(-13.5, 27.5)); fang1.line(to: pt(-12, 24)); fang1.close()
    cCrimHi.setFill(); fang1.fill()
    let fang2 = NSBezierPath()
    fang2.move(to: pt(-13, 30)); fang2.line(to: pt(-11.5, 27)); fang2.line(to: pt(-10, 30)); fang2.close()
    cCrimHi.setFill(); fang2.fill()

    // Logotype
    drawText("BRAIN", x: x, y: y + 43 * scale, w: boxW, h: 14 * scale, font: fMono(12.5 * scale, bold: true), color: cCrimHi, align: .center, ls: 0)
    drawText("CATALYST", x: x, y: y + 55.5 * scale, w: boxW, h: 11 * scale, font: fMono(8.5 * scale, bold: true), color: cCrimson, align: .center, ls: 0)
    ctx.restoreGState()
}

func drawInnerChrome(gameTitle: String, secTitle: String, pageNum: Int, totalPages: Int, langTag: String) {
    fillRect(0, 0, pageW, pageH, cPaper)
    // Header bar
    fillRect(0, 0, pageW, 38, cDarkBlue)
    drawLine(0, 38, pageW, 38, color: cGold, lw: 2.0)
    drawText(gameTitle, x: mL, y: 10, w: 220, h: 18, font: fMono(11.5, bold: true), color: .white, ls: 0)
    drawText(secTitle, x: mL + 150, y: 12, w: 290, h: 16, font: fJP(9.0, bold: true), color: cCyan, ls: 0)
    drawText(String(format: "PAGE %02d / %02d", pageNum, totalPages), x: pageW - mR - 95, y: 12, w: 95, h: 16, font: fMono(8.5, bold: true), color: cGold, align: .right, ls: 0)

    // Footer bar
    fillRect(0, pageH - 24, pageW, 24, cObsidian)
    drawLine(0, pageH - 24, pageW, pageH - 24, color: cCrimson, lw: 1.4)
    drawText("\(gameTitle) — OFFICIAL MANUAL (\(langTag))", x: mL, y: pageH - 17, w: 270, h: 12, font: fMono(7.2), color: cLightTxt, ls: 0)
    drawText("(C)2026 BRAIN CATALYST  /  TAK.H", x: pageW - mR - 230, y: pageH - 17, w: 230, h: 12, font: fMono(7.2, bold: true), color: cGold, align: .right, ls: 0)
}

func drawSectionH2(_ title: String, y: CGFloat) -> CGFloat {
    fillRect(mL, y + 1, 3.5, 13, cCrimson)
    drawText(title, x: mL + 9, y: y, w: cW - 9, h: 16, font: fJP(10.5, bold: true), color: cInk, ls: 0)
    return y + 19
}

func drawCard(x: CGFloat, y: CGFloat, w: CGFloat, h: CGFloat, title: String, badge: String, accent: NSColor, bodyLines: [String], fontSize: CGFloat = 8.1) {
    fillRect(x, y, w, h, cCard, stroke: cBorder, lw: 0.7, radius: 3)
    fillRect(x, y, w, 2.5, accent)
    drawText(title, x: x + 9, y: y + 7, w: w - 68, h: 15, font: fJP(8.9, bold: true), color: cInk, ls: 0)
    let bw: CGFloat = 54
    fillRect(x + w - bw - 8, y + 6.5, bw, 12.5, accent, radius: 2)
    drawText(badge, x: x + w - bw - 8, y: y + 8, w: bw, h: 11, font: fMono(6.5, bold: true), color: .white, align: .center, ls: 0)
    var cy = y + 24
    for line in bodyLines {
        let used = drawText(line, x: x + 9, y: cy, w: w - 18, h: h - (cy - y) - 4, font: fJP(fontSize), color: cText, ls: 2.2)
        cy += used + 3.5
    }
}

func drawTable(x: CGFloat, y: CGFloat, colW: [CGFloat], headers: [String], rows: [[String]], rowH: CGFloat = 19, fontSize: CGFloat = 7.7) -> CGFloat {
    let totalW = colW.reduce(0, +)
    fillRect(x, y, totalW, 18, cDarkBlue)
    var cx = x
    for (i, h) in headers.enumerated() {
        drawText(h, x: cx + 5, y: y + 4.5, w: colW[i] - 8, h: 12, font: fJP(7.8, bold: true), color: .white, ls: 0)
        cx += colW[i]
    }
    var cy = y + 18
    for (ri, r) in rows.enumerated() {
        let bg = (ri % 2 == 1) ? cRowAlt : cCard
        fillRect(x, cy, totalW, rowH, bg, stroke: cBorder, lw: 0.5)
        cx = x
        for (ci, cell) in r.enumerated() {
            let isKey = (ci == 0)
            drawText(cell, x: cx + 5, y: cy + 3.5, w: colW[ci] - 8, h: rowH - 5, font: fJP(fontSize, bold: isKey), color: isKey ? cInk : cText, ls: 1.5)
            cx += colW[ci]
        }
        cy += rowH
    }
    return cy
}

func drawCoverPage(
    volTag: String, specTag: String, kicker: String, mainTitle: String, subTitle: String,
    badge: String, shotPath: String, desc: String, specs: [(String, String)], romName: String
) {
    fillRect(0, 0, pageW, pageH, cObsidian)
    // Subtle dark celestial upper glow
    fillRect(20, 20, pageW - 40, 260, NSColor(calibratedRed: 0.06, green: 0.10, blue: 0.18, alpha: 0.65), radius: 6)
    // Ornate double frame
    fillRect(16, 16, pageW - 32, pageH - 32, nil, stroke: cBlueRim, lw: 1.6)
    fillRect(20, 20, pageW - 40, pageH - 40, nil, stroke: NSColor(calibratedRed: 0.85, green: 0.72, blue: 0.32, alpha: 0.55), lw: 0.7)

    // Top badges
    fillRect(36, 36, 155, 20, NSColor(calibratedRed: 0.85, green: 0.72, blue: 0.32, alpha: 0.10), stroke: cGold, lw: 0.8, radius: 2)
    drawText(volTag, x: 36, y: 40.5, w: 155, h: 13, font: fMono(8.2, bold: true), color: cGold, align: .center, ls: 0)

    fillRect(pageW - 36 - 175, 36, 175, 20, NSColor(calibratedRed: 0.26, green: 0.90, blue: 0.95, alpha: 0.08), stroke: cCyan, lw: 0.8, radius: 2)
    drawText(specTag, x: pageW - 36 - 175, y: 40.5, w: 175, h: 13, font: fMono(8.0, bold: true), color: cCyan, align: .center, ls: 0)
    drawLine(36, 66, pageW - 36, 66, color: NSColor(calibratedRed: 0.26, green: 0.90, blue: 0.95, alpha: 0.28), lw: 0.8)

    // Hero title
    drawText(kicker, x: 36, y: 80, w: pageW - 72, h: 15, font: fMono(8.8, bold: true), color: NSColor(calibratedRed: 0.37, green: 0.86, blue: 0.47, alpha: 1.0), align: .center, ls: 0)
    drawText(mainTitle, x: 36, y: 98, w: pageW - 72, h: 42, font: fMono(28, bold: true), color: .white, align: .center, ls: 0)
    drawText(subTitle, x: 36, y: 138, w: pageW - 72, h: 18, font: fJP(11, bold: true), color: cGold, align: .center, ls: 0)

    // Manual red ribbon
    let rbW: CGFloat = 228
    fillRect((pageW - rbW) / 2, 164, rbW, 22, cCrimson, stroke: NSColor(calibratedWhite: 1.0, alpha: 0.28), lw: 0.7, radius: 2)
    drawText(badge, x: (pageW - rbW) / 2, y: 169, w: rbW, h: 14, font: fJP(9.2, bold: true), color: .white, align: .center, ls: 0)

    // Large crisp MSX1 title screenshot (256x192 -> 340x255)
    let sw: CGFloat = 340
    let sh: CGFloat = 255
    drawPixelShot(shotPath, x: (pageW - sw) / 2, y: 204, w: sw, h: sh, caption: nil, darkFrame: true)

    // Description block
    fillRect(38, 478, pageW - 76, 98, NSColor(calibratedRed: 0.08, green: 0.12, blue: 0.21, alpha: 0.92), stroke: cBlueRim, lw: 0.7, radius: 3)
    fillRect(38, 478, 3.5, 98, cCyan)
    drawText(desc, x: 50, y: 488, w: pageW - 96, h: 82, font: fJP(8.9), color: cLightTxt, ls: 3.4)

    // 4 Spec boxes
    let boxW = (pageW - 76 - 24) / 4
    for (i, sp) in specs.enumerated() {
        let bx = 38 + CGFloat(i) * (boxW + 8)
        fillRect(bx, 592, boxW, 48, NSColor(calibratedRed: 0.09, green: 0.14, blue: 0.24, alpha: 0.92), stroke: cBlueRim, lw: 0.7, radius: 3)
        drawText(sp.0, x: bx + 7, y: 599, w: boxW - 14, h: 11, font: fMono(6.8, bold: true), color: cMuted, ls: 0)
        drawText(sp.1, x: bx + 7, y: 614, w: boxW - 14, h: 22, font: fJP(8.2, bold: true), color: .white, ls: 1.5)
    }

    // Bottom Brand & Official Credits
    drawLine(36, 706, pageW - 36, 706, color: NSColor(calibratedRed: 0.85, green: 0.72, blue: 0.32, alpha: 0.45), lw: 0.9)
    drawBrainCatalystLogo(x: 36, y: 720, scale: 1.15)
    drawText("(C)2026 BRAIN CATALYST", x: pageW - 36 - 270, y: 734, w: 270, h: 16, font: fMono(10.5, bold: true), color: cGold, align: .right, ls: 0)
    drawText("TAK.H / ALL RIGHTS RESERVED.", x: pageW - 36 - 270, y: 753, w: 270, h: 14, font: fMono(8.8, bold: true), color: cLightTxt, align: .right, ls: 0)
    drawText("ROM FILE: \(romName)", x: pageW - 36 - 270, y: 774, w: 270, h: 13, font: fMono(7.8), color: cMuted, align: .right, ls: 0)
}

func drawBrandBanner(y: CGFloat, title: String, desc: String) {
    fillRect(mL, y, cW, 86, cObsidian, stroke: cCrimson, lw: 1.2, radius: 4)
    drawText(title, x: mL + 14, y: y + 10, w: cW - 170, h: 15, font: fMono(9.5, bold: true), color: cGold, ls: 0)
    drawText(desc, x: mL + 14, y: y + 27, w: cW - 170, h: 32, font: fJP(7.8), color: cLightTxt, ls: 2.0)
    drawText("(C)2026 BRAIN CATALYST  /  TAK.H / ALL RIGHTS RESERVED.", x: mL + 14, y: y + 63, w: cW - 170, h: 14, font: fMono(7.8, bold: true), color: cGold, ls: 0)
    drawBrainCatalystLogo(x: mL + cW - 148, y: y + 12, scale: 0.92)
}

func drawCallout(y: CGFloat, h: CGFloat, text: String) {
    fillRect(mL, y, cW, h, cCallBg, stroke: cCallRim, lw: 0.8, radius: 3)
    fillRect(mL, y, 3.5, h, cGoldDark)
    drawText(text, x: mL + 11, y: y + 7, w: cW - 20, h: h - 12, font: fJP(8.1), color: NSColor(calibratedRed: 0.25, green: 0.18, blue: 0.02, alpha: 1.0), ls: 2.3)
}

func createPDF(_ path: String, drawPages: () -> Void) {
    var mediaBox = CGRect(x: 0, y: 0, width: pageW, height: pageH)
    let url = URL(fileURLWithPath: path)
    guard let ctx = CGContext(url as CFURL, mediaBox: &mediaBox, nil) else {
        fatalError("Cannot create PDF context at \(path)")
    }
    let nsCtx = NSGraphicsContext(cgContext: ctx, flipped: false)
    NSGraphicsContext.saveGraphicsState()
    NSGraphicsContext.current = nsCtx
    drawPages()
    NSGraphicsContext.restoreGraphicsState()
    ctx.closePDF()
}

func beginP() {
    var box = CGRect(x: 0, y: 0, width: pageW, height: pageH)
    NSGraphicsContext.current?.cgContext.beginPage(mediaBox: &box)
}
func endP() {
    NSGraphicsContext.current?.cgContext.endPDFPage()
}

// ============================================================================
// BUILD 1 & 2: NOVA: RUNE MATRIX (JP & EN)
// ============================================================================
func buildRuneMatrixManual(jp: Bool) {
    let outPath = rmDir + "/docs/" + (jp ? "NOVA_RUNE_MATRIX_Manual_JP.pdf" : "NOVA_RUNE_MATRIX_Manual_EN.pdf")
    createPDF(outPath) {
        // PAGE 1: COVER
        beginP()
        if jp {
            drawCoverPage(
                volTag: "NOVA SERIES VOL.1",
                specTag: "MSX1 32KB ROM / SCREEN 1",
                kicker: "ISOMETRIC 25-BIT XOR TACTICS",
                mainTitle: "NOVA: RUNE MATRIX",
                subTitle: "召喚士ノーバ ― 5×5 反転戦術パズル＆サバイバル",
                badge: "公式取扱説明書（日本語版）",
                shotPath: rmShots + "/01_title_screen.png",
                desc: "古代神殿の5×5クォータービュー魔方陣を操る召喚士 NOVA（ノーバ）となり、3連ルーンピースを XOR（排他的論理和）で重ね合わせて魔力を制御せよ。縦5列・横5行・対角線2本の全12ラインのいずれかに5つのルーンを一直線に揃えれば魔力が解放され、ルーンと邪悪なインプを一掃できる。全30面の本格思考型 PUZZLE MODE と、極限のスコアアタック ENDLESS MODE を1本のMSX1 32KBカートリッジに凝縮。",
                specs: [
                    ("PLATFORM", "MSX1標準 / C-BIOS対応"),
                    ("MEDIA / SIZE", "32KB Plain ROM"),
                    ("VIDEO / AUDIO", "SCREEN 1 / PSG 3ch"),
                    ("GAME MODES", "PUZZLE 30面 + ENDLESS")
                ],
                romName: "nova_rune_matrix.rom"
            )
        } else {
            drawCoverPage(
                volTag: "NOVA SERIES VOL.1",
                specTag: "MSX1 32KB ROM / SCREEN 1",
                kicker: "ISOMETRIC 25-BIT XOR TACTICS",
                mainTitle: "NOVA: RUNE MATRIX",
                subTitle: "5x5 ISOMETRIC XOR PUZZLE & SURVIVAL",
                badge: "OFFICIAL INSTRUCTION MANUAL (EN)",
                shotPath: rmShots + "/01_title_screen.png",
                desc: "Step into the ancient sanctum as NOVA, Keeper of the 5x5 Isometric Rune Matrix. Cast 3-rune pieces onto the board using bitwise XOR: empty cells ignite while lit cells extinguish. Align 5 lit runes along any of the 12 lines (5 rows, 5 columns, 2 diagonals) to clear runes and banish invading Imps. Features 30 solver-verified Puzzle Stages and an intense Endless Survival Mode inside a single MSX1 32KB ROM cartridge.",
                specs: [
                    ("PLATFORM", "MSX1 (C-BIOS)"),
                    ("MEDIA / SIZE", "32KB Plain ROM"),
                    ("VIDEO / AUDIO", "SCREEN 1 / PSG 3ch"),
                    ("GAME MODES", "PUZZLE (30) + ENDLESS")
                ],
                romName: "nova_rune_matrix.rom"
            )
        }
        endP()

        // PAGE 2: RULES & CONTROLS
        beginP()
        drawInnerChrome(
            gameTitle: "NOVA: RUNE MATRIX",
            secTitle: jp ? "基本ルール ＆ 操作方法" : "CORE RULES & CONTROLS",
            pageNum: 2, totalPages: 4, langTag: jp ? "JP" : "EN"
        )
        var y: CGFloat = 54
        y = drawSectionH2(jp ? "1. 画面の見方 ＆ 基本ルール（25ビット XOR ＆ 12ライン消去）" : "1. Screen Layout & Core Mechanics (25-Bit XOR & 12 Lines)", y: y)
        drawPixelShot(rmShots + "/02_puzzle_stage01_start.png", x: mL, y: y, w: 184, h: 142, caption: jp ? "PUZZLE MODE 画面（Stage 01）" : "PUZZLE MODE Screen (Stage 01)")
        drawCard(
            x: mL + 194, y: y, w: cW - 194, h: 155,
            title: jp ? "XOR配置とライン消去の仕組み" : "How XOR & Line Clears Work",
            badge: "CORE RULE", accent: cBlueRim,
            bodyLines: jp ? [
                "• XOR配置：3連ピースを重ねると空マスは点灯(ON)、点灯マスは消灯(OFF)に反転します。",
                "• 12ライン同時消去：縦5・横5・斜め2の計12ラインで5マス揃った列が一斉に消滅します。",
                "• Mode A自動クランプ：盤面端で回転しても3マスすべてが5×5内に自動で収まります。",
                "• 上部ステータス：ステージ番号、手数(STEP/MOV)、消去ライン数(LIN)、スコア(SCR)を表示。"
            ] : [
                "• Bitwise XOR: Casting a 3-rune piece ignites empty cells (ON) and extinguishes lit cells (OFF).",
                "• 12-Line Clear: Completing 5 lit runes along any row, column, or diagonal clears them all at once.",
                "• Mode A Auto-Clamp: Rotating near edges automatically keeps all 3 runes inside the 5x5 grid.",
                "• Top HUD Bar: Displays Stage, Step/Moves left, cleared Lines (LIN), Imps, and Score (SCR)."
            ]
        )
        y += 172

        y = drawSectionH2(jp ? "2. 操作方法（キーボード ＆ ジョイスティック1）" : "2. Controls (Keyboard & Joystick Port 1)", y: y)
        y = drawTable(
            x: mL, y: y,
            colW: [122, 128, 78, cW - 328],
            headers: jp ? ["操作内容", "キーボード", "ジョイスティック1", "機能・詳細"] : ["Action", "Keyboard", "Joystick 1", "Description"],
            rows: jp ? [
                ["カーソル移動", "↑ ↓ ← →", "方向キー", "クォータービュー45°軸（左上/右下/左下/右上）に沿って移動"],
                ["決定 / 配置", "SPACE / Z", "トリガーA", "タイトルで開始 ／ プレイ中は現在位置にピースをXOR配置"],
                ["回転 / 交換", "X / M / SHIFT", "トリガーB", "PUZZLE：90°回転 ／ ENDLESS：手札とSTOCKを交換"],
                ["手札カード切替", "C / TAB", "—", "PUZZLE MODEで未使用の手札カード（1〜6）を順番に選択"],
                ["1手戻す (UNDO)", "U / BS", "—", "PUZZLE MODEで直前の盤面と手札へ戻す（最大6手分記憶）"],
                ["リトライ", "R", "—", "現在のステージまたはENDLESSを初期状態から即座にやり直し"],
                ["タイトル復帰", "Q", "—", "誤爆防止のためESCではなく Q キーでタイトル画面へ戻る"]
            ] : [
                ["Move Cursor", "UP / DN / LT / RT", "D-Pad", "Moves cursor along the 45-deg isometric axes (NW/SE/SW/NE)"],
                ["Confirm / Cast", "SPACE / Z", "Button A", "Start on Title / Cast current 3-rune piece via XOR in play"],
                ["Rotate / Swap", "X / M / SHIFT", "Button B", "Puzzle: Rotate 90-deg CW / Endless: Swap active & STOCK"],
                ["Cycle Hand", "C / TAB", "—", "Select next unused hand card (1–6) in Puzzle Mode"],
                ["Undo 1 Move", "U / BS", "—", "Rewind board & hand state (6-step stack in Puzzle Mode)"],
                ["Retry Stage", "R", "—", "Instantly restart the current stage or Endless session"],
                ["Quit to Title", "Q", "—", "Dedicated Q key prevents accidental ESC quits"]
            ],
            rowH: 26
        ) + 14

        let hw = (cW - 12) / 2
        drawCard(
            x: mL, y: y, w: hw, h: 112,
            title: jp ? "起動方法（MSX1実機 ＆ openMSX）" : "Getting Started (MSX1 & openMSX)",
            badge: "BOOT", accent: cEmerald,
            bodyLines: jp ? [
                "MSX1実機（RAM 16KB以上）または openMSX（C-BIOS対応）に nova_rune_matrix.rom をセットして起動します。",
                "タイトル画面では上下キーでモード選択、PUZZLE選択時は左右キーで開始ステージ（01〜30）を自由に選べます。"
            ] : [
                "Run nova_rune_matrix.rom on MSX1 hardware (16KB+ RAM) or openMSX (fully C-BIOS compatible).",
                "On the Title Screen, press Up/Down to pick Puzzle or Endless, and Left/Right to select starting Stage 01–30."
            ]
        )
        drawCard(
            x: mL + hw + 12, y: y, w: hw, h: 112,
            title: jp ? "5種類の3連ルーンピース" : "Five 3-Rune Piece Types",
            badge: "5 TYPES", accent: cGoldDark,
            bodyLines: jp ? [
                "直線（I型）、L字（2種）、斜め3連、小三角の5種・計20フォームが登場します。",
                "特に小三角やL字の90°回転を活用すると、盤面中央の4ライン交差点を使った華麗な同時消しが狙えます。"
            ] : [
                "Master 5 archetypes across 20 rotated forms: Straight, L-Bend (2 variants), Diagonal Trio, and Mini Triangle.",
                "Combining 90-deg rotations unlocks high-value multi-line intersections across the center cell."
            ]
        )
        endP()

        // PAGE 3: PUZZLE MODE & GIMMICKS
        beginP()
        drawInnerChrome(
            gameTitle: "NOVA: RUNE MATRIX",
            secTitle: jp ? "PUZZLE MODE（全30面）＆ ギミック攻略" : "PUZZLE MODE (30 STAGES) & GIMMICKS",
            pageNum: 3, totalPages: 4, langTag: jp ? "JP" : "EN"
        )
        y = 54
        y = drawSectionH2(jp ? "3. PUZZLE MODE（全探索ソルバー検証済み・全30ステージ）" : "3. PUZZLE MODE (30 Exhaustively Verified Stages)", y: y)
        y += drawText(
            jp ? "左右パネルに配られた手札カード（1〜6番）をすべて使い切り、盤面上のルーンを1つ残らず全消去すればクリアです。手札の使用順序や回転は自由で、全30面すべて「最終手のライン消去で盤面が完全に空になる」解が保証されています。"
               : "Use every card in your hand (left & right side panels, cards 1–6) to leave the 5x5 board completely empty. Cards can be played in any order or rotation, and all 30 stages are verified by an exhaustive DFS solver to finish with a clean final-move clear.",
            x: mL, y: y, w: cW, h: 40, font: fJP(8.4), color: cText, ls: 2.5
        ) + 10

        drawCard(
            x: mL, y: y, w: hw, h: 124,
            title: jp ? "全30面のステップアップ構成" : "30-Stage Difficulty Curve",
            badge: "30 STAGES", accent: cBlueRim,
            bodyLines: jp ? [
                "• Stage 01〜05（入門）：XOR相殺、中央4ライン交差、回転の基本を学べる手作り導入面。",
                "• Stage 06〜15（戦術）：手札枚数が増え、仕込みとライン仕上げの順序読みが重要に。",
                "• Stage 16〜30（上級）：石柱と永遠の炎が複合する本格パズル。"
            ] : [
                "• Stages 01–05 (Tutorial): Hand-crafted stages teaching XOR cancellation, center hubs, and rotation.",
                "• Stages 06–15 (Tactician): Larger hands demanding careful sequencing and setup.",
                "• Stages 16–30 (Grandmaster): Interlocking Pillars and Eternal Flames."
            ]
        )
        drawCard(
            x: mL + hw + 12, y: y, w: hw, h: 124,
            title: jp ? "手札操作と6手UNDOの活用" : "Hand Selection & 6-Step Undo",
            badge: "TACTICS", accent: cCrimson,
            bodyLines: jp ? [
                "• 黄色カーソル >1 が現在選択中の手札です。C キーで別カードにいつでも切替可能。",
                "• 失敗しても U キーで最大6手前まで即座に巻き戻せます。",
                "• 下部メッセージ枠にギミックに応じたノーバのヒントが常時表示されます。"
            ] : [
                "• Gold cursor >1 marks the active hand card. Press C anytime to pick another card.",
                "• Press U to rewind up to 6 moves without losing your thought process.",
                "• Check the ornate dialog box at the bottom for stage-specific tactical hints."
            ]
        )
        y += 140

        y = drawSectionH2(jp ? "4. 盤面ギミック解説（石柱 PILLAR ＆ 永遠の炎 FLAME）" : "4. Board Gimmicks (Stone Pillars & Eternal Flames)", y: y)
        drawPixelShot(rmShots + "/05_puzzle_gimmicks_pillars_flames.png", x: mL, y: y, w: 184, h: 142, caption: jp ? "石柱（PILLAR）と永遠の炎（FLAME）" : "Stone Pillars & Eternal Flames")
        drawCard(
            x: mL + 194, y: y, w: cW - 194, h: 155,
            title: jp ? "特殊マスのルールと攻略法" : "Special Tile Rules & Strategy",
            badge: "GIMMICKS", accent: cGoldDark,
            bodyLines: jp ? [
                "• 石柱（PILLAR）：盤面を塞ぐ不動の障害物です。ピースを重ねて置けず、石柱を含むラインは5マス揃えることができません。石柱を避けたラインで消去を組みます。",
                "• 永遠の炎（ETERNAL FLAME）：常に点灯(ON)扱いとなり、XOR反転しても消えない特殊ルーンです。ライン消去の起点として何度でも利用できるため、炎を通るラインを軸に組み立てるのが攻略の鍵です。"
            ] : [
                "• Stone Pillar (PILLAR): Immovable obstacle blocking piece placement. Any line passing through a Pillar can never be completed—route clears around them.",
                "• Eternal Flame (FLAME): Permanently ignited (ON) and immune to XOR toggling. Use Flames as reusable anchors to trigger repeated 5-in-a-row clears across intersecting axes."
            ]
        )
        y += 172

        let sw2 = (cW - 16) / 2
        let sh2: CGFloat = 178
        drawPixelShot(rmShots + "/03_puzzle_line_flash.png", x: mL, y: y, w: sw2, h: sh2, caption: jp ? "5マス一直線でライン消去フラッシュ発動！" : "5-in-a-Row Line Clear Flash!")
        drawPixelShot(rmShots + "/04_puzzle_stage01_clear.png", x: mL + sw2 + 16, y: y, w: sw2, h: sh2, caption: jp ? "全消去でステージクリア！ノーバ回転祝福" : "Stage Clear — NOVA's 360-deg Spin!")
        y += sh2 + 24

        drawCallout(
            y: y, h: 52,
            text: jp ? "【攻略のコツ】 中央マス (2, 2) は「縦・横・右下がり斜め・左下がり斜め」の 4ラインすべてが交差する最重要ポイントです。最終手を中央に通して複数ラインを同時消去する展開を意識すると、難関ステージも鮮やかに解けます。"
                     : "PRO TIP: The center cell (2, 2) lies at the intersection of 4 lines simultaneously (row, column, and both diagonals). Routing your finishing piece through the center lets you wipe multiple lines in a single cast!"
        )
        endP()

        // PAGE 4: ENDLESS MODE & CREDITS
        beginP()
        drawInnerChrome(
            gameTitle: "NOVA: RUNE MATRIX",
            secTitle: jp ? "ENDLESS MODE ＆ シリーズ案内" : "ENDLESS MODE & SERIES LINEUP",
            pageNum: 4, totalPages: 4, langTag: jp ? "JP" : "EN"
        )
        y = 54
        y = drawSectionH2(jp ? "5. ENDLESS MODE（サバイバル・スコアアタック）" : "5. ENDLESS MODE (Survival & High-Score Challenge)", y: y)
        drawPixelShot(rmShots + "/06_endless_mode_imps.png", x: mL, y: y, w: 184, h: 142, caption: jp ? "ENDLESS MODE（インプ出現中）" : "ENDLESS MODE with Invading Imp")
        drawCard(
            x: mL + 194, y: y, w: cW - 194, h: 155,
            title: jp ? "残り手数・STOCK・インプ撃退" : "Move Economy, STOCK & Imps",
            badge: "SURVIVAL", accent: cCrimson,
            bodyLines: jp ? [
                "• 初期手数は 10 MOVES（最大 20）。1手置くたびに1減り、0になるとゲームオーバーです。",
                "• X キーで左の STOCK 枠とピースをいつでも交換可能。右の NEXT を見て計画的に配置！",
                "• 2ライン以上の同時消しや盤面全消しで、手数を大きく黒字回復できます。",
                "• 4ターンごとに赤インプ（最大2体）が出現。インプのマスをライン消去に巻き込むと撃退ボーナス（+2 MOVES / +500PT）！"
            ] : [
                "• Start with 10 MOVES (max 20). Each cast costs 1 move; hitting 0 ends the run.",
                "• Press X to swap your piece with STOCK on the left, while planning ahead via NEXT on the right.",
                "• Chain multi-line clears and All Clears to keep your Move gauge overflowing.",
                "• Every 4 turns, an Imp spawns (up to 2). Clear a line across an Imp to banish it (+2 MOVES / +500 PT)!"
            ]
        )
        y += 174

        y = drawSectionH2(jp ? "6. スコア ＆ 手数回復テーブル（ENDLESS MODE）" : "6. Scoring & Move Recovery Table (ENDLESS MODE)", y: y)
        y = drawTable(
            x: mL, y: y,
            colW: [165, 95, 95, cW - 355],
            headers: jp ? ["達成アクション", "手数回復", "スコアボーナス", "備考"] : ["Combo / Action", "Move Recovery", "Score Bonus", "Notes"],
            rows: jp ? [
                ["SINGLE LINE（1ライン）", "+1 MOVE", "基本ライン点", "消費した1手を実質チャラにする基本行動"],
                ["DOUBLE（2ライン同時）", "+3 MOVES", "+400 PT", "手数を増やす主力コンボ。積極的に狙おう"],
                ["TRIPLE（3ライン同時）", "+6 MOVES", "+1,200 PT", "ピンチを一気に挽回する強力コンボ"],
                ["QUADRUPLE（4ライン同時）", "+12 MOVES", "大幅ボーナス", "中央交点を絡めた究極の4ライン消し！"],
                ["ALL CLEAR（盤面全消し）", "+3 MOVES", "+2,000 PT", "盤面のルーンを0個にした瞬間に追加獲得"],
                ["IMP BANISHED（インプ撃退）", "+2 MOVES", "+500 PT", "インプのいるマスを5マス消去に巻き込む"]
            ] : [
                ["SINGLE LINE", "+1 MOVE", "Base Line Score", "Offsets the move spent to cast the piece"],
                ["DOUBLE (2 Lines)", "+3 MOVES", "+400 PT", "Main engine for net-positive Move growth"],
                ["TRIPLE (3 Lines)", "+6 MOVES", "+1,200 PT", "High-value recovery combo under pressure"],
                ["QUADRUPLE (4 Lines)", "+12 MOVES", "Massive Bonus", "Ultimate 4-way center-hub clear!"],
                ["ALL CLEAR", "+3 MOVES", "+2,000 PT", "Awarded whenever the board hits 0 lit runes"],
                ["IMP BANISHED", "+2 MOVES", "+500 PT", "Clear any 5-rune line intersecting an Imp"]
            ],
            rowH: 22
        ) + 22

        drawCard(
            x: mL, y: y, w: cW, h: 98,
            title: jp ? "同時発表・姉妹作のご案内：NOVA: MATRIX 25" : "Twin Release Companion: NOVA: MATRIX 25",
            badge: "VOL.2", accent: cEmerald,
            bodyLines: jp ? [
                "同じ召喚士ノーバ＆5×5マトリックスの世界観で贈る8-in-1パズル集『NOVA: MATRIX 25』も同時リリース！",
                "一筆書き（86面）・ナンバーリンク・パイプ回路・ライツアウト・氷滑り・2Dルービック・さめがめ・2048の全8モード（全230ステージ／目標）に加え、16種の実績メダルと12文字Base32パスワードセーブ機能を搭載しています。"
            ] : [
                "Launching simultaneously in the NOVA Series is NOVA: MATRIX 25—an 8-in-1 5x5 MSX1 puzzle anthology!",
                "Enjoy One-Stroke (86 stages), Rune Link, Circuit, Toggle, Ice Slide, 2D Rubik, Same Rune, and classic 2048 (230 total challenges), complete with 16 Achievement Medals and a 12-character Base32 Password Save system."
            ]
        )

        drawBrandBanner(
            y: pageH - 126,
            title: "BRAIN CATALYST / NOVA SERIES",
            desc: jp ? "MSX1の標準スペック（Z80A・TMS9918A・AY-3-8910・32KB Flat ROM）の制約の中で、心地よい操作感と奥深いロジックを追求するレトロゲームレーベル。"
                     : "Crafting sharp, tactile 8-bit strategy and logic experiences for authentic MSX1 hardware (Z80A / TMS9918A / AY-3-8910 / 32KB Flat ROM)."
        )
        endP()
    }
    print("WROTE:", outPath)
}

// ============================================================================
// BUILD 3 & 4: NOVA: MATRIX 25 (JP & EN)
// ============================================================================
func drawModeCard(y: CGFloat, shot: String, title: String, badge: String, badgeCol: NSColor, text: String, h: CGFloat = 112) -> CGFloat {
    fillRect(mL, y, cW, h, cCard, stroke: cBorder, lw: 0.7, radius: 3)
    fillRect(mL, y, 3.0, h, badgeCol)
    drawPixelShot(shot, x: mL + 9, y: y + 8, w: 124, h: h - 16, caption: nil, darkFrame: true)
    let tx = mL + 143
    let tw = cW - 152
    drawText(title, x: tx, y: y + 9, w: tw - 66, h: 15, font: fJP(9.5, bold: true), color: cInk, ls: 0)
    fillRect(mL + cW - 68, y + 8, 58, 13, badgeCol, radius: 2)
    drawText(badge, x: mL + cW - 68, y: y + 9.5, w: 58, h: 11, font: fMono(6.6, bold: true), color: .white, align: .center, ls: 0)
    drawText(text, x: tx, y: y + 28, w: tw, h: h - 34, font: fJP(8.1), color: cText, ls: 2.4)
    return y + h + 9
}

func buildMatrix25Manual(jp: Bool) {
    let outPath = m25Dir + "/docs/" + (jp ? "NOVA_MATRIX_25_Manual_JP.pdf" : "NOVA_MATRIX_25_Manual_EN.pdf")
    createPDF(outPath) {
        // PAGE 1: COVER
        beginP()
        if jp {
            drawCoverPage(
                volTag: "NOVA SERIES VOL.2",
                specTag: "MSX1 32KB ROM / SCREEN 2",
                kicker: "8-IN-1 5x5 RUNE PUZZLE COLLECTION",
                mainTitle: "NOVA: MATRIX 25",
                subTitle: "5×5＝25マスで極める8大ルーンパズル集",
                badge: "公式取扱説明書（日本語版）",
                shotPath: m25Shots + "/preview_title.png",
                desc: "すべてが 5×5（全25マス）の神殿盤面で完結する8種類の思考型パズルを、1本のMSX1 32KBカートリッジに凝縮！一筆書き（86面）・ナンバーリンク・パイプ回路・ライツアウト・氷滑り・2Dルービック・さめがめ・2048の 全230ステージ／目標 に加え、やり込みを讃える 16種の実績メダル と、SRAMなし実機でも進行を保存できる 12文字Base32パスワード機能 を搭載。",
                specs: [
                    ("PLATFORM", "MSX1標準 / C-BIOS対応"),
                    ("MEDIA / SIZE", "32KB Flat ROM"),
                    ("VIDEO / AUDIO", "SCREEN 2 / PSG 3ch"),
                    ("CONTENT", "8モード / 230面 / 16実績")
                ],
                romName: "nova_matrix25.rom"
            )
        } else {
            drawCoverPage(
                volTag: "NOVA SERIES VOL.2",
                specTag: "MSX1 32KB ROM / SCREEN 2",
                kicker: "8-IN-1 5x5 RUNE PUZZLE COLLECTION",
                mainTitle: "NOVA: MATRIX 25",
                subTitle: "EIGHT CLASSIC LOGIC PUZZLES ON A 5x5 GRID",
                badge: "OFFICIAL INSTRUCTION MANUAL (EN)",
                shotPath: m25Shots + "/preview_title.png",
                desc: "Eight timeless brain-teasers unified inside a single 5x5 (25-cell) rune sanctum on one MSX1 32KB cartridge! Master 230 total stages and challenges across One-Stroke (86), Rune Link (30), Circuit (30), Toggle (20), Ice Slide (20), 2D Rubik (20), Same Rune (20), and classic 2048 (4 goal tiers)—complete with 16 Achievement Medals and a battery-free 12-character Base32 Password Save system.",
                specs: [
                    ("PLATFORM", "MSX1 (C-BIOS)"),
                    ("MEDIA / SIZE", "32KB Flat ROM"),
                    ("VIDEO / AUDIO", "SCREEN 2 / PSG 3ch"),
                    ("CONTENT", "8 Modes / 230 / 16 Medals")
                ],
                romName: "nova_matrix25.rom"
            )
        }
        endP()

        // PAGE 2: CONTROLS & MODES 1-4
        beginP()
        drawInnerChrome(
            gameTitle: "NOVA: MATRIX 25",
            secTitle: jp ? "共通操作 ＆ 収録モード（1〜4）" : "CONTROLS & MODES 1–4",
            pageNum: 2, totalPages: 4, langTag: jp ? "JP" : "EN"
        )
        var y: CGFloat = 54
        y = drawSectionH2(jp ? "1. 共通操作ガイド（タイトル ＆ プレイ中）" : "1. Universal Controls (Title & Gameplay)", y: y)
        y = drawTable(
            x: mL, y: y,
            colW: [105, 145, cW - 250],
            headers: jp ? ["画面", "キー / ジョイスティック", "機能"] : ["Screen", "Keyboard / Joystick", "Function"],
            rows: jp ? [
                ["タイトル画面", "↑↓←→ / Q・E / Z・SPC", "モード選択（1〜8）／ 開始ステージ切替 ／ ゲーム開始"],
                ["タイトル画面", "H（実績） / R（パスワード）", "MEDALS（16実績一覧） ／ PASSWORD（セーブ・ロード）を開く"],
                ["プレイ共通", "↑↓←→ / Z・SPC / X・U", "移動・スライド ／ メイン操作（決定・回転CW・消去）／ サブ操作（戻す・回転CCW等）"],
                ["プレイ共通", "R / Q・E / M / ESC", "リトライ ／ 前後ステージ切替 ／ BGM切替 ／ タイトル画面へ戻る"]
            ] : [
                ["Title Screen", "Arrows / Q,E / Z,SPC", "Select Mode (1–8) / Pick starting Stage / Start Game"],
                ["Title Screen", "H (Medals) / R (Pass)", "Open MEDALS (16 Achievements) or PASSWORD Save/Load"],
                ["In-Game", "Arrows / Z,SPC / X,U", "Move or Slide / Primary Action (Confirm, CW, Pop) / Secondary Action"],
                ["In-Game", "R / Q,E / M / ESC", "Retry / Prev & Next Stage / Toggle PSG BGM / Return to Title"]
            ],
            rowH: 27
        ) + 14

        y = drawSectionH2(jp ? "2. 収録パズルモード解説（前半：モード 1〜4）" : "2. Puzzle Modes Guide (Modes 1–4)", y: y)
        y = drawModeCard(
            y: y, shot: m25Shots + "/preview_stage01_clear.png",
            title: jp ? "1. ONE-STROKE（一筆書き）" : "1. ONE-STROKE (Hamiltonian Path)",
            badge: "86 STAGES", badgeCol: cBlueRim,
            text: jp ? "番号チェックポイント 1 → 2 → … → N を昇順に通りながら、全25マスを重複なく一筆書きで繋ぐハミルトン路パズル。逆方向に戻ると自動で1歩後退し、H キーで次の一手を示すスマートヒント（ルート逸脱時は1歩巻き戻し）も使えます。"
                     : "Trace one unbroken path visiting all 25 cells while hitting numbered checkpoints 1 -> 2 -> ... -> N in strict order. Stepping back smoothly undoes moves, and pressing H activates NOVA's Smart Hint (flashes the next step or rewinds a wrong branch)."
        )
        y = drawModeCard(
            y: y, shot: m25Shots + "/preview_link_mid.png",
            title: jp ? "2. RUNE LINK（ナンバーリンク）" : "2. RUNE LINK (Numberlink)",
            badge: "30 STAGES", badgeCol: cBlueRim,
            text: jp ? "盤面上にある同じ数字のペア（1〜5）同士を、線が交差しないように繋ぎ、全25マスを隙間なく埋め尽くすとクリア。数字の上で Z を押して線を引き始め、相方の数字へ接続します。X キーで1歩戻す／引き直し消去が可能です。"
                     : "Connect every matching pair of numbered endpoints (1–5) with non-crossing conduits while filling all 25 cells. Press Z on a number to grab and draw its path; press X to step back or erase an existing conduit."
        )
        y = drawModeCard(
            y: y, shot: m25Shots + "/preview_circ.png",
            title: jp ? "3. CIRCUIT（パイプ回転回路）" : "3. CIRCUIT (NetWalk Pipe Rotation)",
            badge: "30 STAGES", badgeCol: cEmerald,
            text: jp ? "ゴールド＆エメラルドの専用電源コアから全25マスのパイプへ通電させるとクリア。Z で時計回り、X で反時計回りに90°回転します。初級（Stage 01〜10）は電源コアが初期から正解向き、中・上級（Stage 11〜30）は電源コア自体も回転して解きます。"
                     : "Rotate pipes (Z clockwise, X counter-clockwise) to energize all 25 tiles from the directional Emerald Power Source Core. Beginner Stages 01–10 start with the core aligned; Advanced Stages 11–30 scramble the power core orientation too!"
        )
        _ = drawModeCard(
            y: y, shot: m25Shots + "/preview_tog.png",
            title: jp ? "4. TOGGLE（ライツアウト）" : "4. TOGGLE (Lights Out)",
            badge: "20 STAGES", badgeCol: cBlueRim,
            text: jp ? "マスを選んで Z を押すと、そのマスと上下左右の計5マスの点灯／消灯が反転します。盤面のルーンをすべて消灯（25/25 OFF）にすればクリア！最小2手から8手まで段階的に難度が上がります。"
                     : "Press Z on any tile to toggle its ON/OFF state along with its 4 orthogonal neighbors (cross pattern). Turn every rune OFF (25/25) to clear the stage, progressing cleanly from 2-move to 8-move puzzles."
        )
        endP()

        // PAGE 3: MODES 5-8
        beginP()
        drawInnerChrome(
            gameTitle: "NOVA: MATRIX 25",
            secTitle: jp ? "収録モード（5〜8）ガイド" : "MODES 5–8 GUIDE",
            pageNum: 3, totalPages: 4, langTag: jp ? "JP" : "EN"
        )
        y = 54
        y = drawSectionH2(jp ? "3. 収録パズルモード解説（後半：モード 5〜8）" : "3. Puzzle Modes Guide (Modes 5–8)", y: y)
        y = drawModeCard(
            y: y, shot: m25Shots + "/preview_ice.png",
            title: jp ? "5. ICE SLIDE（氷の床スライド）" : "5. ICE SLIDE (Gliding Labyrinth)",
            badge: "20 STAGES", badgeCol: cBlueRim,
            text: jp ? "方向キーを押すと、エメラルドクリスタルが壁またはシアン色の岩柱にぶつかるまで一直線に滑り続けます。岩をストッパーとして利用し、ピタッとゴールドの星ゴール上で止まればクリア！"
                     : "Press a direction to glide the emerald crystal across frictionless ice until stopped by a wall or cyan rock pillar. Use obstacles strategically to land directly on the Gold Star Goal!",
            h: 120
        )
        y = drawModeCard(
            y: y, shot: m25Shots + "/preview_rub.png",
            title: jp ? "6. 2D RUBIK（二次元ルービック）" : "6. 2D RUBIK (Row/Col Loop Shift)",
            badge: "20 STAGES", badgeCol: cBlueRim,
            text: jp ? "行または列をまるごと1マスずつ循環スライドさせて盤面を整列させます。Z で現在の行を右へ1マス循環、X で現在の列を下へ1マス循環。1段目を「1」、2段目を「2」…5段目を「5」に揃えるとクリア（正しい段の数字は金色に発光）。"
                     : "Press Z to cyclically shift the current row right by 1, or X to shift the current column down by 1. Align Row 1 with all 1s, Row 2 with all 2s, through Row 5 with all 5s (correctly placed numbers glow Gold).",
            h: 120
        )
        y = drawModeCard(
            y: y, shot: m25Shots + "/preview_same.png",
            title: jp ? "7. SAME RUNE（さめがめ消去）" : "7. SAME RUNE (Connected Elimination)",
            badge: "20 STAGES", badgeCol: cBlueRim,
            text: jp ? "上下左右に2個以上隣り合った同じルーンの塊にカーソルを合わせて Z で一括消去！消えた上のマスは重力で落下し、空になった列は左へ詰まります。全20面すべて「全消し（25/25）」できることが検証済みです。"
                     : "Select any orthogonally connected group of 2 or more matching runes and press Z to clear them. Remaining tiles drop downward with gravity and empty columns compact left. All 20 boards are verified 100% clearable.",
            h: 120
        )

        // Mode 8 (2048) double-shot feature card
        let h2048: CGFloat = 178
        fillRect(mL, y, cW, h2048, cCard, stroke: cBorder, lw: 0.7, radius: 3)
        fillRect(mL, y, 3.0, h2048, cGoldDark)
        drawText(jp ? "8. 2048（クラシック数字合成チャレンジ）" : "8. 2048 (Classic Number Merge)", x: mL + 12, y: y + 9, w: cW - 86, h: 16, font: fJP(9.8, bold: true), color: cInk, ls: 0)
        fillRect(mL + cW - 68, y + 8, 58, 13, cGoldDark, radius: 2)
        drawText("4 GOALS", x: mL + cW - 68, y: y + 9.5, w: 58, h: 11, font: fMono(6.6, bold: true), color: .white, align: .center, ls: 0)

        drawPixelShot(m25Shots + "/preview_2048.png", x: mL + 12, y: y + 29, w: 122, h: 94, caption: jp ? "通常プレイ画面" : "Classic 5x5 Play")
        drawPixelShot(m25Shots + "/preview_2048_clear.png", x: mL + 142, y: y + 29, w: 122, h: 94, caption: jp ? "2〜2048 全11種タイル" : "All 11 Color Tiles")
        drawText(
            jp ? "方向キーで盤面全体をスライドし、同じ数字を合体させて倍々（2 → 4 → 8 → … → 2048）に育てる定番パズルの5×5版。1手ごとに 2(90%) または 4(10%) が出現します。\n\n• Q / E キーで4段階の目標ステージを切替：\n  ST.01: 256 ／ ST.02: 512 ／ ST.03: 1024 ／ ST.04: 2048\n• 左HUDの MAX に現在の最大数字を表示。動ける手がなくなると NO MOVES! を通知します。"
               : "Slide all tiles in 4 directions to merge identical numbers (2 -> 4 -> 8 -> ... -> 2048). Every move spawns a new 2 (90%) or 4 (10%).\n\n• Switch 4 target milestones via Q / E:\n  ST.01: 256 / ST.02: 512 / ST.03: 1024 / ST.04: 2048\n• Current highest tile appears under MAX on the left HUD; deadlocked boards alert NO MOVES!.",
            x: mL + 274, y: y + 30, w: cW - 284, h: 140, font: fJP(8.0), color: cText, ls: 2.3
        )
        y += h2048 + 18

        drawCallout(
            y: y, h: 58,
            text: jp ? "【全8モード統一HUD設計】 画面左パネルには各モードの目標・現在値（NEXT / LINK / POWR / MAX等）と手数（MOVE）、右パネルにはモード別クリア数（CLEAR）と5段階ルーンエネルギーゲージ、下部ウィンドウにはノーバのメッセージと操作バーを共通配置しています。"
                     : "UNIFIED HUD DESIGN: Across all 8 games, the left panel displays the live mode metric (NEXT / LINK / POWR / MAX) and move counter, the right panel tracks stage clears (CLEAR), the 5-segment Rune Energy bar, and BGM toggle, while the bottom box shows NOVA's prompts and keycaps."
        )
        endP()

        // PAGE 4: 16 MEDALS, 12-CHAR PASSWORD & CREDITS
        beginP()
        drawInnerChrome(
            gameTitle: "NOVA: MATRIX 25",
            secTitle: jp ? "16実績メダル ＆ 12文字パスワード" : "16 MEDALS & BASE32 PASSWORD",
            pageNum: 4, totalPages: 4, langTag: jp ? "JP" : "EN"
        )
        y = 54
        y = drawSectionH2(jp ? "4. 実績メダルシステム（全16種 — タイトルで H キー）" : "4. Achievement Medals (16 Unlockables — Press H on Title)", y: y)
        drawPixelShot(m25Shots + "/preview_medals.png", x: mL, y: y, w: 162, h: 125, caption: jp ? "MEDALS画面 (Q/Eで2ページ切替)" : "MEDALS (Q/E or L/R: Page 1/2)")

        // 16 Medals compact 2-column table inside right card
        let mx = mL + 170
        let mw = cW - 170
        fillRect(mx, y, mw, 186, cCard, stroke: cBorder, lw: 0.7, radius: 3)
        fillRect(mx, y, mw, 2.5, cGoldDark)
        drawText(jp ? "全16実績チェックリスト（新規解除時はクリア画面で通知！）" : "All 16 Medals (New unlocks celebrate on Stage Clear!)", x: mx + 8, y: y + 7, w: mw - 16, h: 14, font: fJP(8.3, bold: true), color: cInk, ls: 0)

        let medals: [(String, String)] = jp ? [
            ("01 FIRST STEP", "いずれか1面クリア"),
            ("02 1-STROKE 10", "M1を10面クリア"),
            ("03 PATH LEGEND", "M1全86面クリア"),
            ("04 LINK ADEPT", "M2を10面クリア"),
            ("05 CIRCUIT PRO", "M3を10面クリア"),
            ("06 LIGHTS OUT", "M4を10面クリア"),
            ("07 ICE RUNNER", "M5を10面クリア"),
            ("08 RUBIK SAGE", "M6を10面クリア"),
            ("09 RUNE BREAKER", "M7を10面クリア"),
            ("10 2048 MASTER", "M8全4目標クリア"),
            ("11 ALL 8 MODES", "全8種各1面クリア"),
            ("12 25 CLEARS", "合計25面クリア"),
            ("13 CENTURION", "合計100面クリア"),
            ("14 PURE MIND", "ノーヒント5連続"),
            ("15 SWIFT SOLVE", "10手以内クリア"),
            ("16 MATRIX SAGE", "実績12個以上解除")
        ] : [
            ("01 FIRST STEP", "Clear any 1 stage"),
            ("02 1-STROKE 10", "Clear 10 in M1"),
            ("03 PATH LEGEND", "Clear all 86 in M1"),
            ("04 LINK ADEPT", "Clear 10 in M2"),
            ("05 CIRCUIT PRO", "Clear 10 in M3"),
            ("06 LIGHTS OUT", "Clear 10 in M4"),
            ("07 ICE RUNNER", "Clear 10 in M5"),
            ("08 RUBIK SAGE", "Clear 10 in M6"),
            ("09 RUNE BREAKER", "Clear 10 in M7"),
            ("10 2048 MASTER", "Clear all 4 in M8"),
            ("11 ALL 8 MODES", "1+ clear in all 8"),
            ("12 25 CLEARS", "25 total clears"),
            ("13 CENTURION", "100 total clears"),
            ("14 PURE MIND", "5x no-hint streak"),
            ("15 SWIFT SOLVE", "Clear in <=10 moves"),
            ("16 MATRIX SAGE", "Unlock 12+ medals")
        ]
        let colW2 = (mw - 20) / 2
        for i in 0..<8 {
            let ry = y + 26 + CGFloat(i) * 19.2
            let left = medals[i]
            let right = medals[i + 8]
            drawText(left.0, x: mx + 8, y: ry, w: 94, h: 13, font: fMono(6.8, bold: true), color: cInk, ls: 0)
            drawText(left.1, x: mx + 86, y: ry, w: colW2 - 80, h: 13, font: fJP(6.7), color: cText, align: .right, ls: 0)
            drawText(right.0, x: mx + 12 + colW2, y: ry, w: 94, h: 13, font: fMono(6.8, bold: true), color: cInk, ls: 0)
            drawText(right.1, x: mx + 12 + colW2 + 82, y: ry, w: colW2 - 80, h: 13, font: fJP(6.7), color: cText, align: .right, ls: 0)
            if i < 7 {
                drawLine(mx + 8, ry + 15.5, mx + mw - 8, ry + 15.5, color: cRowAlt, lw: 0.6)
            }
        }
        y += 200

        y = drawSectionH2(jp ? "5. 12文字 Base32 パスワード（タイトルで R キー）" : "5. 12-Character Base32 Password (Press R on Title)", y: y)
        drawPixelShot(m25Shots + "/preview_password.png", x: mL, y: y, w: 162, h: 125, caption: jp ? "PASSWORD画面 (XXXX-XXXX-XXXX)" : "PASSWORD (XXXX-XXXX-XXXX)")
        drawCard(
            x: mL + 170, y: y, w: cW - 170, h: 138,
            title: jp ? "電池不要のセーブ＆ロード機能" : "Battery-Free Save & Restore",
            badge: "BASE32", accent: cCrimson,
            bodyLines: jp ? [
                "• 保存：タイトルで R を押すと、8モードの到達度と16実績を圧縮した12文字コード（例：MXX5-8FJR-V2YT）を自動表示します。",
                "• 復元：左右キーで桁を選び、上下キーで文字を合わせて Z / SPACE を押すと検証後に復元されます（R で現在状態を再生成）。",
                "• 誤入力防止：見間違えやすい 0 / O / 1 / I / L を除いた32文字セットと4bitチェックサム＋XORスクランブルで1文字のミスも確実に検出します。"
            ] : [
                "• Save: Press R on the Title Screen to encode all 8 mode clear counts and 16 medals into a 12-character code (e.g. MXX5-8FJR-V2YT).",
                "• Load: Move the gold cursor with Left/Right, change characters with Up/Down, and press Z / SPACE to validate and restore (R regenerates current state).",
                "• Error Detection: Uses an unambiguous 32-char alphabet (omitting 0/O/1/I/L) with a 4-bit rolling checksum & XOR scramble."
            ]
        )
        y += 154

        drawCard(
            x: mL, y: y, w: cW, h: 90,
            title: jp ? "同時発表・姉妹作のご案内：NOVA: RUNE MATRIX" : "Twin Release Companion: NOVA: RUNE MATRIX",
            badge: "VOL.1", accent: cEmerald,
            bodyLines: jp ? [
                "同じ召喚士ノーバが活躍するクォータービューXOR戦術パズル『NOVA: RUNE MATRIX』も同時リリース！",
                "3連ルーンピースを重ねて全12ラインを同時消去する全30面のPUZZLE MODE（石柱・永遠の炎ギミック搭載）と、4ターンごとに出現するインプを撃退して競うENDLESS MODEを収録しています。"
            ] : [
                "Also launching in the NOVA Series is NOVA: RUNE MATRIX—an isometric 25-bit XOR tactical puzzle & survival cartridge!",
                "Cast 3-rune pieces to trigger 12-line clears across 30 solver-verified Puzzle Stages (featuring Pillars & Eternal Flames) and fight off invading Imps in Endless Mode."
            ]
        )

        drawBrandBanner(
            y: pageH - 126,
            title: "BRAIN CATALYST / NOVA SERIES",
            desc: jp ? "MSX1の標準スペック（Z80A・TMS9918A・AY-3-8910・32KB Flat ROM）で、何度でも遊びたくなる論理パズルと手触りを届けるレトロゲームレーベル。"
                     : "Crafting sharp, tactile 8-bit strategy and logic experiences for authentic MSX1 hardware (Z80A / TMS9918A / AY-3-8910 / 32KB Flat ROM)."
        )
        endP()
    }
    print("WROTE:", outPath)
}

try? FileManager.default.createDirectory(atPath: rmDir + "/docs", withIntermediateDirectories: true)
try? FileManager.default.createDirectory(atPath: m25Dir + "/docs", withIntermediateDirectories: true)

buildRuneMatrixManual(jp: true)
buildRuneMatrixManual(jp: false)
buildMatrix25Manual(jp: true)
buildMatrix25Manual(jp: false)
print("ALL_4_MANUALS_DONE")
