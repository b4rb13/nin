"""Validate outlines and spacing in the static and variable desktop and web fonts."""

from pathlib import Path
from io import BytesIO
from itertools import product
import pathops
from fontTools.ttLib import TTFont
from fontTools.pens.recordingPen import RecordingPen
from fontTools.varLib.instancer import instantiateVariableFont

from variable import CLEARANCE, MASTERS, WEIGHTS, kerning, stem, style_name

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


def collisions(font, paths, kern, pairs):
    cm = font.getBestCmap()
    result = []
    for a, b in pairs:
        g1, g2 = cm[ord(a)], cm[ord(b)]
        dx = font["hmtx"][g1][0] + kern.get((g1, g2), 0)
        left, right = paths[a], paths[b]
        if left.bounds[2] < right.bounds[0] + dx:
            continue
        overlap = pathops.op(
            left, right.transform(translateX=dx), pathops.PathOp.INTERSECTION
        )
        if overlap.area > 1:
            result.append((a + b, round(overlap.area)))
    return result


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
    overlaps = collisions(desktop, paths, kern, product(paths, repeat=2))
    print(
        style,
        len(expected),
        "Armenian characters,",
        len(kern),
        "pairs adjusted,",
        len(paths) ** 2,
        "pairs checked,",
        len(overlaps),
        "collisions",
        overlaps[:30],
    )
    assert not overlaps


def check_variable(italic):
    label = "VariableItalic" if italic else "Variable"
    light_style = style_name(400, italic)
    faces = {w: TTFont(root / "fonts" / (stem(w, italic) + ".ttf")) for w in WEIGHTS}
    cm = faces[400].getBestCmap()
    desktop, web = [TTFont(root / "fonts" / f"Nin-{label}.{ext}") for ext in ("ttf", "woff2")]
    for tag in ("fvar", "STAT", "gvar", "HVAR", "GPOS", "GDEF", "GSUB"):
        assert desktop.getTableData(tag) == web.getTableData(tag), (label, tag)
    for font in (desktop, web):
        axis, = font["fvar"].axes
        assert (axis.axisTag, axis.minValue, axis.defaultValue, axis.maxValue) == ("wght", 100, 400, 900)
        names = font["name"].getDebugName
        assert names(1) == names(16) == "Nin Variable"
        assert names(6) == "NinVariable-" + light_style
        assert names(5) == faces[400]["name"].getDebugName(5)
        assert bool(font["OS/2"].fsSelection & 1) == italic
        assert font.getBestCmap() == cm
        assert font.getGlyphOrder() == faces[400].getGlyphOrder()
        instances = font["fvar"].instances
        assert [i.coordinates["wght"] for i in instances] == list(WEIGHTS)
        assert [names(i.subfamilyNameID) for i in instances] == [style_name(w, italic) for w in WEIGHTS]
        assert len({names(i.postscriptNameID) for i in instances}) == len(WEIGHTS)

    targets = {w: kerning(font) for w, font in faces.items()}
    for pair, value in CLEARANCE[light_style].items():
        targets[400][tuple(cm[ord(ch)] for ch in pair)] = value
    for weight, face in faces.items():
        woff = TTFont(root / "fonts" / (stem(weight, italic) + ".woff2"))
        for font in (face, woff):
            names = font["name"].getDebugName
            assert "fvar" not in font and font.getBestCmap() == cm
            assert names(6) == stem(weight, italic)
            assert names(16) == "Nin" and names(17) == style_name(weight, italic)
            assert names(5) == desktop["name"].getDebugName(5)
            assert font["OS/2"].usWeightClass == weight
            assert bool(font["OS/2"].fsSelection & 1) == italic
        assert kerning(woff) == kerning(face)
        # Check both variable containers at the masters and the named instances
        # against the desktop font. Web and desktop variation tables are identical.
        for vf in ((desktop, web) if weight in MASTERS else (desktop,)):
            instance = instantiateVariableFont(vf, {"wght": weight})
            # TrueType rounds fractional interpolated points on serialization.
            if weight not in MASTERS:
                buf = BytesIO()
                instance.save(buf)
                instance = TTFont(buf)
            assert instance["hmtx"].metrics == face["hmtx"].metrics == woff["hmtx"].metrics, (label, weight)
            assert kerning(instance) == targets[weight], (label, weight, "kerning")
            for glyph in face.getGlyphOrder():
                assert outline(face, glyph) == outline(instance, glyph) == outline(woff, glyph), (label, weight, glyph)

    letters = [chr(c) for c in sorted(expected)]
    extra = CLEARANCE[light_style]
    previous = {}
    for weight in sorted(set(WEIGHTS) | {137, 250, 375, 425, 475, 537, 550, 675, 750, 862}):
        instance = faces.get(weight) or instantiateVariableFont(desktop, {"wght": weight})
        lo, hi = next((a, b) for a, b in zip(MASTERS, MASTERS[1:]) if a <= weight <= b)
        start, end = targets[lo], targets[hi]
        factor = (weight - lo) / (hi - lo)
        pairs = targets[weight] if weight in targets else kerning(instance)
        for p in start.keys() | end.keys():
            value = start.get(p, 0) * (1 - factor) + end.get(p, 0) * factor
            assert abs(pairs.get(p, 0) - value) <= 1, (weight, p)
        paths = {}
        gs = instance.getGlyphSet()
        all_visible = weight in (100, 900)
        chars = {chr(c) for c, n in cm.items() if instance["hmtx"][n][0] and instance["glyf"][n].numberOfContours}
        for ch in (chars if all_visible else set(letters).union(*extra)):
            n = cm[ord(ch)]
            p = paths[ch] = pathops.Path()
            gs[n].draw(p.getPen(glyphSet=gs))
            if not instance["glyf"][n].isComposite():
                simple = pathops.simplify(p)
                assert abs(simple.area - p.area) < 1, (label, weight, ch)
                assert len(list(simple.contours)) == len(list(p.contours)), (label, weight, ch)
        for ch in "բԹթտռՆինAVax":
            n = cm[ord(ch)]
            a, b, mid = [f["glyf"][n].coordinates for f in (faces[lo], faces[hi], instance)]
            if weight in WEIGHTS:
                path = pathops.Path()
                gs[n].draw(path.getPen())
                density = path.area / instance["hmtx"][n][0]
                assert density > previous.get(n, 0), (label, weight, ch)
                previous[n] = density
            assert len(a) == len(b) == len(mid)
            for first, last, actual in zip(a, b, mid):
                for x, y, z in zip(first, last, actual):
                    assert abs(x + (y - x) * factor - z) <= 1, (label, weight, ch)
        overlaps = collisions(instance, paths, pairs, product(paths if all_visible else letters, repeat=2))
        overlaps += collisions(instance, paths, pairs, extra)
        assert not overlaps, (label, weight, overlaps[:10])
    print(label, "four masters and nine named instances matched, ten custom weights checked")


check_variable(False)
check_variable(True)
