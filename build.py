"""Build Nin's 18 static faces and two variable fonts from the editable masters."""
from pathlib import Path
from types import SimpleNamespace

from fontTools.pens.cu2quPen import Cu2QuPointPen
from fontTools.pens.ttGlyphPen import TTGlyphPointPen
from fontTools.ttLib import TTFont
from fontTools.ufoLib import UFOReader

from fontTools.varLib.instancer import instantiateVariableFont

from spacing import kern, master_layout
from variable import MASTERS, WEIGHTS, build_variable, remove_hints, stem, style_name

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


def load_master(font, path, style, weight):
    # The complete masters include Latin, marks, ligatures and Armenian. Read all
    # contours before resolving a composite, even when its base sorts later.
    with UFOReader(path) as source:
        info = SimpleNamespace()
        source.readInfo(info)
        assert (info.unitsPerEm, info.styleName, info.openTypeOS2WeightClass) == (1000, style, weight)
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
        master_layout(font, source.readKerning(), widths)
        for n, width in widths.items():
            g = font["glyf"][n]
            g.recalcBounds(font["glyf"])
            font["hmtx"][n] = width, g.xMin

    # Instructions from the Latin 400 reference different points and stems.
    remove_hints(font)


def build_master(italic, weight):
    base = "Italic" if italic else "Regular"
    filename = "italic" if italic else "normal"
    font = TTFont(
        ROOT / "source" / f"instrument-serif-latin-400-{filename}.woff2",
        recalcTimestamp=False,
    )
    if weight == 400:
        glyphs, kerning = read_master(ROOT / "source" / f"Nin-Armenian-{base}.ufo")
    order = font.getGlyphOrder().copy()
    for c in ARMENIAN_ORDER:
        assert not font.getBestCmap().get(ord(c))
        name = f"uni{ord(c):04X}"
        if weight == 400:
            width, g = glyphs[c]
            g.recalcBounds(font["glyf"])
            font["glyf"][name] = g
            font["hmtx"][name] = width, g.xMin
        for table in font["cmap"].tables:
            if table.isUnicode():
                table.cmap[ord(c)] = name
        order.append(name)
    font.setGlyphOrder(order)
    if weight != 400:
        path = ROOT / "source" / (stem(weight, italic) + ".ufo")
        load_master(font, path, style_name(weight, italic), weight)
    else:
        kern(font, kerning)
    font["OS/2"].recalcUnicodeRanges(font)
    credit = "Armenian additions" if weight == 400 else "Armenian additions and weight adaptations"
    font["name"].setName(font["name"].getDebugName(0)
        + f"; {credit} Copyright 2026 The Nin Project Authors (https://github.com/b4rb13/nin).",
        0, 3, 1, 0x409)
    save_static(font, weight, italic)


def save_static(font, weight, italic):
    style = style_name(weight, italic)
    psname = stem(weight, italic)
    # Legacy menus support four style buttons per family. Give each additional
    # weight its own linked pair, retaining the Nin typographic family.
    linked = weight in (400, 700)
    bold = weight == 700
    font["head"].macStyle = int(bold) | (int(italic) << 1)
    os2 = font["OS/2"]
    os2.usWeightClass = weight
    os2.fsSelection = (os2.fsSelection & ~0x61) | int(italic) | (32 if bold else 0 if italic else 64)
    if weight != 400:
        os2.recalcAvgCharWidth(font)
    name = font["name"]
    for k, v in {
        1: "Nin" if linked else "Nin " + WEIGHTS[weight],
        2: style if linked else style_name(400, italic),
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


def write_stylesheets():
    for variable in (False, True):
        rules = []
        for weight in ([None] if variable else WEIGHTS):
            for italic in (False, True):
                family = "Nin Variable" if variable else "Nin"
                filename = ("Nin-Variable" + ("Italic" if italic else "")) if variable else stem(weight, italic)
                rules.append(f"""@font-face {{
  font-family: "{family}";
  src: url("./{filename}.woff2") format("woff2");
  font-style: {"italic" if italic else "normal"};
  font-weight: {"100 900" if variable else weight};
  font-display: swap;
}}
""")
        (OUT / ("nin-variable.css" if variable else "nin.css")).write_text("\n".join(rules))


if __name__ == "__main__":
    for weight in MASTERS:
        for italic in (False, True):
            build_master(italic, weight)
    for italic in (False, True):
        vf = build_variable(OUT, italic)
        for weight in WEIGHTS:
            if weight in MASTERS:
                continue
            font = instantiateVariableFont(vf, {"wght": weight}, static=True)
            if "STAT" in font:
                del font["STAT"]
            font["name"].names = [n for n in font["name"].names if n.nameID < 25]
            save_static(font, weight, italic)
    write_stylesheets()
