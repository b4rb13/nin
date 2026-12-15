// Smoke-test discovery and shaping without installing fonts for the user.
import CoreText
import Foundation

let styles = ["Regular", "Italic", "Bold", "BoldItalic"]
let urls = styles.map { URL(fileURLWithPath: "fonts/Nin-\($0).ttf") }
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
