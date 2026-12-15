"""Build Nin's four static faces from the editable UFOs and Latin subsets."""
from pathlib import Path
from types import SimpleNamespace

from fontTools.pens.cu2quPen import Cu2QuPointPen
from fontTools.pens.ttGlyphPen import TTGlyphPointPen
from fontTools.ttLib import TTFont
from fontTools.ufoLib import UFOReader

from spacing import kern, bold_layout

# Keep the original glyph IDs independent of an editor's display order.
ARMENIAN_ORDER = (
    "սամվկնեւլևոհրիղըօծժքջթբդգզցէխձճյշչպռտփֆՍՄԿԽ"
    "ԱՀՕՈՌՐԴՂԸԲԳԹԺԻԵԷԼՎԾՓՔՖՒՆՊԶՉՇՃՏՅՑՁՋ֏֊՝՛՚՞՜՟։"
)
ROOT = Path(__file__).parent
OUT = ROOT / "fonts"
OUT.mkdir(exist_ok=True)
VERSION = (ROOT / "VERSION").read_text().strip()
major, minor, patch = map(int, VERSION.split("."))
assert 0 <= minor < 10 and 0 <= patch < 100
FONT_VERSION = f"{major}.{minor}{patch:02d}"


def read_master(path):
    glyphs = {}
    with UFOReader(path) as source:
        info = SimpleNamespace()
        source.readInfo(info)
        if info.unitsPerEm != 1000:
            raise ValueError("Expected a 1000-unit grid")
        gs = source.getGlyphSet()
        index = {name: chr(code) for name, codes in gs.getUnicodes().items()
                 for code in codes if chr(code) in ARMENIAN_ORDER}
        if set(index.values()) != set(ARMENIAN_ORDER) or len(index) != len(ARMENIAN_ORDER):
            raise ValueError("Expected one drawing for each of the 86 Armenian characters")
        for name, char in index.items():
            record = SimpleNamespace()
            pen = TTGlyphPointPen(None)
            gs.readGlyph(name, record, Cu2QuPointPen(pen, 0.6))
            glyphs[char] = round(record.width), pen.glyph()
        kern = {}
        for (left, right), value in source.readKerning().items():
            if left not in index or right not in index:
                raise ValueError("Expected individual Armenian kerning pairs")
            kern[index[left] + index[right]] = round(value)
    return glyphs, kern


def load_bold(font, path, style):
    # Both 700 masters include Latin, marks, ligatures and Armenian. Read all
    # contours before resolving a composite, even when its base sorts later.
    with UFOReader(path) as source:
        info = SimpleNamespace()
        source.readInfo(info)
        assert (info.unitsPerEm, info.styleName, info.openTypeOS2WeightClass) == (1000, style, 700)
        gs = source.getGlyphSet()
        assert set(gs.keys()) == set(font.getGlyphOrder())
        assert {code: n for n, codes in gs.getUnicodes().items() for code in codes} == font.getBestCmap()
        widths = {}
        for n in font.getGlyphOrder():
            point_pen = TTGlyphPointPen(gs)
            record = SimpleNamespace(width=0)
            gs.readGlyph(n, record, Cu2QuPointPen(point_pen, 0.6))
            font["glyf"][n] = point_pen.glyph()
            widths[n] = round(record.width)
        bold_layout(font, source.readKerning(), widths)
        for n, width in widths.items():
            g = font["glyf"][n]
            g.recalcBounds(font["glyf"])
            font["hmtx"][n] = width, g.xMin

    # Instructions from the Latin 400 reference different points and stems.
    for tag in ("fpgm", "prep", "cvt "):
        if tag in font:
            del font[tag]
    maxp = font["maxp"]
    maxp.maxZones = 1
    maxp.maxTwilightPoints = maxp.maxStorage = maxp.maxFunctionDefs = 0
    maxp.maxInstructionDefs = maxp.maxStackElements = maxp.maxSizeOfInstructions = 0
    font["head"].flags &= ~0x1C
    font["head"].macStyle |= 1
    os2 = font["OS/2"]
    os2.usWeightClass = 700
    os2.fsSelection = (os2.fsSelection & ~0x40) | 0x20
    os2.recalcAvgCharWidth(font)


def build(italic, bold=False):
    base = "Italic" if italic else "Regular"
    style = ("Bold Italic" if italic else "Bold") if bold else base
    psname = "Nin-" + style.replace(" ", "")
    filename = "italic" if italic else "normal"
    font = TTFont(
        ROOT / "source" / f"instrument-serif-latin-400-{filename}.woff2",
        recalcTimestamp=False,
    )
    if not bold:
        glyphs, kerning = read_master(ROOT / "source" / f"Nin-Armenian-{base}.ufo")
    order = font.getGlyphOrder().copy()
    for c in ARMENIAN_ORDER:
        assert not font.getBestCmap().get(ord(c))
        name = f"uni{ord(c):04X}"
        if not bold:
            width, g = glyphs[c]
            g.recalcBounds(font["glyf"])
            font["glyf"][name] = g
            font["hmtx"][name] = width, g.xMin
        for table in font["cmap"].tables:
            if table.isUnicode():
                table.cmap[ord(c)] = name
        order.append(name)
    font.setGlyphOrder(order)
    if bold:
        load_bold(font, ROOT / "source" / f"{psname}.ufo", style)
    else:
        kern(font, kerning)
    font["OS/2"].recalcUnicodeRanges(font)
    name = font["name"]
    credit = "Armenian additions and bold adaptations" if bold else "Armenian additions"
    for k, v in {
        0: name.getDebugName(0)
        + f"; {credit} Copyright 2026 The Nin Project Authors (https://github.com/b4rb13/nin).",
        1: "Nin",
        2: style,
        3: f"{FONT_VERSION};NONE;{psname}",
        4: "Nin " + style,
        5: f"Version {FONT_VERSION}",
        6: psname,
        8: "The Nin Project Authors",
        9: "The Instrument Serif Project Authors and the Nin Project Authors",
        10: "An Armenian and Latin display serif based on Instrument Serif.",
        11: "https://github.com/b4rb13/nin",
        16: "Nin",
        17: style,
        13: "Licensed under the SIL Open Font License, Version 1.1.",
        14: "https://openfontlicense.org/",
    }.items():
        name.setName(v, k, 3, 1, 0x409)
    font["head"].fontRevision = float(FONT_VERSION)
    font.flavor = None
    font.save(OUT / (psname + ".ttf"))
    font.flavor = "woff2"
    font.save(OUT / (psname + ".woff2"))
    print(style, len(font.getGlyphOrder()), "glyphs")


if __name__ == "__main__":
    for bold in (False, True):
        for italic in (False, True):
            build(italic, bold)
