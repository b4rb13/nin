// Smoke-test discovery and shaping without installing fonts for the user.
import CoreText
import Foundation

for style in ["Regular", "Italic"] {
    let url = URL(fileURLWithPath: "fonts/Nin-\(style).ttf")
    var error: Unmanaged<CFError>?
    guard CTFontManagerRegisterFontsForURL(url as CFURL, .process, &error) else {
        fatalError("Core Text registration failed: \(String(describing: error?.takeRetainedValue()))")
    }
    defer { CTFontManagerUnregisterFontsForURL(url as CFURL, .process, nil) }
    let postscript = "Nin-\(style)"
    let font = CTFontCreateWithName(postscript as CFString, 56, nil)
    precondition((CTFontCopyFamilyName(font) as String) == "Nin")
    precondition((CTFontCopyPostScriptName(font) as String) == postscript)
    precondition(CTFontGetSymbolicTraits(font).contains(.traitItalic) == (style == "Italic"))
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
