"""Validate the actual output outlines and encoded layout of all four faces."""

from pathlib import Path
from itertools import product
import pathops
from fontTools.ttLib import TTFont
from fontTools.pens.recordingPen import RecordingPen

root = Path(__file__).parent
expected = {
    *range(0x531, 0x557),
    *range(0x561, 0x588),
    *range(0x55A, 0x560),
    0x589,
    0x58A,
    0x58F,
}


def outline(f, n):
    p = RecordingPen()
    f.getGlyphSet()[n].draw(p)
    return p.value


def spacing(font):
    pairs = {}
    bold = font["OS/2"].usWeightClass == 700
    for layer in font["GPOS"].table.LookupList.Lookup:
        if layer.LookupType != 2:
            continue
        for sub in layer.SubTable:
            # In the two 400s, only the appended Armenian lookup is under test.
            if not bold and not any(n.startswith("uni05") for n in sub.Coverage.glyphs):
                continue
            assert sub.Format == 1
            for first, group in zip(sub.Coverage.glyphs, sub.PairSet):
                for rec in group.PairValueRecord:
                    pairs[(first, rec.SecondGlyph)] = rec.Value1.XAdvance
    return pairs


for style in ["Regular", "Italic", "Bold", "Bold Italic"]:
    italic = "Italic" in style
    bold = "Bold" in style
    source = "italic" if italic else "normal"
    psname = "Nin-" + style.replace(" ", "")
    original = TTFont(root / "source" / f"instrument-serif-latin-400-{source}.woff2")
    desktop = TTFont(root / "fonts" / (psname + ".ttf"))
    web = TTFont(root / "fonts" / (psname + ".woff2"))
    major, minor, patch = map(int, (root / "VERSION").read_text().split("."))
    revision = f"{major}.{minor}{patch:02d}"
    for font in (desktop, web):
        names = font["name"].getDebugName
        assert names(1) == names(16) == "Nin"
        assert names(2) == names(17) == style
        assert names(6) == psname
        assert names(4) == "Nin " + style
        assert names(5) == f"Version {revision}"
        assert f'{font["head"].fontRevision:.3f}' == revision
        assert "Open Font License" in names(13)
        assert font["OS/2"].fsType == 0
        assert font["OS/2"].usWeightClass == (700 if bold else 400)
        assert bool(font["OS/2"].fsSelection & 1) == italic
        assert bool(font["OS/2"].fsSelection & 32) == bold
        assert bool(font["OS/2"].fsSelection & 64) == (style == "Regular")
        assert bool(font["head"].macStyle & 2) == italic
        assert bool(font["head"].macStyle & 1) == bold
        assert font["post"].italicAngle == (-13 if italic else 0)
        assert font["OS/2"].ulUnicodeRange1 & (1 << 10)
    cm = desktop.getBestCmap()
    assert cm == web.getBestCmap()
    for code, name in original.getBestCmap().items():
        assert cm[code] == name
        if not bold:
            assert outline(original, name) == outline(desktop, name), name
            assert original["hmtx"][name] == desktop["hmtx"][name]
    assert set(cm) - set(original.getBestCmap()) == expected
    assert spacing(web) == spacing(desktop)
    kern = spacing(desktop)
    paths = {}
    assert desktop.getGlyphOrder() == web.getGlyphOrder()
    for name in desktop.getGlyphOrder():
        assert outline(desktop, name) == outline(web, name)
        assert desktop["hmtx"][name] == web["hmtx"][name]
    for code in sorted(expected):
        name = cm[code]
        path = pathops.Path()
        desktop.getGlyphSet()[name].draw(path.getPen())
        paths[chr(code)] = path
        assert path.area > 1000 and path.bounds[1] >= -310 and path.bounds[3] <= 990
        simple = pathops.simplify(path)
        assert len(list(path.contours)) == len(list(simple.contours)), (style, chr(code))
        assert abs(path.area - simple.area) < 1, (style, chr(code))
        if chr(code) in "աբգզթժխծձճպռտցԳԶԹԺՋ":
            holes = [p for p in path.contours if not p.clockwise]
            expected_count = 0 if chr(code) in "աբխպռտ" else 1
            assert len(holes) == expected_count, (style, chr(code), len(holes))
            assert all(p.area > 10000 for p in holes), (style, chr(code))
            assert len(list(path.contours)) == 1 + expected_count
        if chr(code) == "բ":
            # Guard the deliberate open gap across the base of the shoulder.
            for y in (range(114, 146) if bold else range(110, 150)):
                for x in range(275, 390):
                    assert not path.contains((x, y)), (style, x, y)
    if bold:
        base = "Italic" if italic else "Regular"
        light = TTFont(root / "fonts" / f"Nin-{base}.ttf")
        for ch in "ԹթտրռոՆինAHan":
            n = cm[ord(ch)]
            drawn = []
            for font in (light, desktop):
                p = pathops.Path()
                font.getGlyphSet()[n].draw(p.getPen())
                drawn.append(p.area / font["hmtx"][n][0])
            assert drawn[1] > 1.22 * drawn[0], (style, ch, drawn)
        for code in sorted(original.getBestCmap()):
            n = cm[code]
            if not desktop["hmtx"][n][0] or not desktop["glyf"][n].numberOfContours:
                continue
            p = pathops.Path()
            desktop.getGlyphSet()[n].draw(p.getPen(glyphSet=desktop.getGlyphSet()))
            paths[chr(code)] = p
            if not desktop["glyf"][n].isComposite():
                assert abs(pathops.simplify(p).area - p.area) < 1, (style, chr(code))
    collisions = []
    for a, b in product(paths, repeat=2):
        g1, g2 = cm[ord(a)], cm[ord(b)]
        dx = desktop["hmtx"][g1][0] + kern.get((g1, g2), 0)
        left, right = paths[a], paths[b]
        if left.bounds[2] < right.bounds[0] + dx:
            continue
        overlap = pathops.op(
            left, right.transform(translateX=dx), pathops.PathOp.INTERSECTION
        )
        if overlap.area > 1:
            collisions.append((a + b, round(overlap.area)))
    print(
        style,
        len(expected),
        "Armenian characters,",
        len(kern),
        "pairs adjusted,",
        len(paths) ** 2,
        "pairs checked,",
        len(collisions),
        "collisions",
        collisions[:30],
    )
    assert not collisions
