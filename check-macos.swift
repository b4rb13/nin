// Smoke-test discovery and shaping without installing fonts for the user.
import CoreText
import Foundation

let styles = ["Regular", "Italic", "Bold", "BoldItalic"]
let additional = ["Thin", "ExtraLight", "Light", "Medium", "SemiBold", "ExtraBold", "Black"]
    .flatMap { [$0, $0 + "Italic"] }
let urls = (styles + additional + ["Variable", "VariableItalic"]).map { URL(fileURLWithPath: "fonts/Nin-\($0).ttf") }
for url in urls {
    var error: Unmanaged<CFError>?
    guard CTFontManagerRegisterFontsForURL(url as CFURL, .process, &error) else {
        fatalError("Core Text registration failed: \(String(describing: error?.takeRetainedValue()))")
    }
}
defer { for url in urls { CTFontManagerUnregisterFontsForURL(url as CFURL, .process, nil) } }
let regular = CTFontCreateWithName("Nin-Regular" as CFString, 56, nil)
for style in styles {
    let postscript = "Nin-\(style)"
    let font = CTFontCreateWithName(postscript as CFString, 56, nil)
    precondition((CTFontCopyFamilyName(font) as String) == "Nin")
    precondition((CTFontCopyPostScriptName(font) as String) == postscript)
    let mask: CTFontSymbolicTraits = [.traitItalic, .traitBold]
    var traits: CTFontSymbolicTraits = []
    if style.contains("Italic") { traits.insert(.traitItalic) }
    if style.contains("Bold") { traits.insert(.traitBold) }
    precondition(CTFontGetSymbolicTraits(font).intersection(mask) == traits)
    guard let linked = CTFontCreateCopyWithSymbolicTraits(regular, 56, nil, traits, mask) else {
        fatalError("Missing linked face for \(style)")
    }
    precondition((CTFontCopyPostScriptName(linked) as String) == postscript)
    let text = "ԱԲԳԴԵԶԷԸԹԺԻԼԽԾԿՀՁՂՃՄՅՆՇՈՉՊՋՌՍՎՏՐՑՒՓՔՕՖ աբգդեզէըթժիլխծկհձղճմյնշոչպջռսվտրցւփքօֆև ՚՛՜՝՞՟։֊֏ · Ինչպե՞ս ես։ Armenia 0123456789 ֏"
    let characters = Array(text.utf16)
    var glyphs = [CGGlyph](repeating: 0, count: characters.count)
    precondition(CTFontGetGlyphsForCharacters(font, characters, &glyphs, characters.count))
    precondition(!glyphs.contains(0))
    let line = NSAttributedString(string: text, attributes: [
        NSAttributedString.Key(kCTFontAttributeName as String): font
    ])
    let shaped = CTLineCreateWithAttributedString(line)
    precondition(CTLineGetGlyphCount(shaped) > 0)
    print("\(postscript) registered and shaped Armenian and Latin text in Core Text.")
}

for style in additional {
    let ps = "Nin-\(style)"
    let font = CTFontCreateWithName(ps as CFString, 56, nil)
    precondition(CTFontCopyPostScriptName(font) as String == ps)
    precondition(CTFontGetSymbolicTraits(font).contains(.traitItalic) == style.hasSuffix("Italic"))
}

// Select a custom weight in each face, with the static family also loaded.
let weightAxis = NSNumber(value: 0x77676874) // wght
for face in ["Regular", "Italic"] {
    let variable = CTFontCreateWithName("NinVariable-\(face)" as CFString, 80, nil)
    precondition(CTFontCopyFamilyName(variable) as String == "Nin Variable")
    precondition((CTFontCopyVariationAxes(variable) as? [NSDictionary])?.count == 1)
    var widths = [Double]()
    for weight in [100, 200, 255, 300, 400, 500, 537, 600, 700, 800, 857, 900] {
        let descriptor = CTFontDescriptorCreateCopyWithVariation(
            CTFontCopyFontDescriptor(variable), weightAxis, CGFloat(weight))
        let font = CTFontCreateWithFontDescriptor(descriptor, 80, nil)
        let values = CTFontCopyVariation(font) as? [NSNumber: NSNumber]
        precondition((values?[weightAxis]?.intValue ?? 400) == weight)
        precondition(CTFontGetSymbolicTraits(font).contains(.traitItalic) == (face == "Italic"))
        let sample = NSAttributedString(string: "Թեթև քամի անտառում · A light breeze", attributes: [
            NSAttributedString.Key(kCTFontAttributeName as String): font
        ])
        let line = CTLineCreateWithAttributedString(sample)
        widths.append(CTLineGetTypographicBounds(line, nil, nil, nil))
    }
    precondition(zip(widths, widths.dropFirst()).allSatisfy { $0 < $1 })
    print("Nin Variable \(face) shaped text at \(widths.count) increasing weights in Core Text.")
}
