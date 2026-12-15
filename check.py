"""Validate the actual output outlines and encoded layout of both styles."""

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
    for layer in font["GPOS"].table.LookupList.Lookup[4:]:
        for sub in layer.SubTable:
            assert sub.Format == 1
            for first, group in zip(sub.Coverage.glyphs, sub.PairSet):
                for rec in group.PairValueRecord:
                    pairs[(first, rec.SecondGlyph)] = rec.Value1.XAdvance
    return pairs


for style, source in [("Regular", "normal"), ("Italic", "italic")]:
    original = TTFont(root / "source" / f"instrument-serif-latin-400-{source}.woff2")
    desktop = TTFont(root / "fonts" / f"Nin-{style}.ttf")
    web = TTFont(root / "fonts" / f"Nin-{style}.woff2")
    major, minor, patch = map(int, (root / "VERSION").read_text().split("."))
    revision = f"{major}.{minor}{patch:02d}"
    for font in (desktop, web):
        names = font["name"].getDebugName
        assert names(1) == names(16) == "Nin"
        assert names(2) == names(17) == style
        assert names(6) == "Nin-" + style
        assert names(4) == "Nin " + style
        assert names(5) == f"Version {revision}"
        assert f'{font["head"].fontRevision:.3f}' == revision
        assert "Open Font License" in names(13)
        assert font["OS/2"].fsType == 0 and font["OS/2"].usWeightClass == 400
        assert bool(font["OS/2"].fsSelection & 1) == (style == "Italic")
        assert bool(font["head"].macStyle & 2) == (style == "Italic")
        assert font["OS/2"].ulUnicodeRange1 & (1 << 10)
    cm = desktop.getBestCmap()
    assert cm == web.getBestCmap()
    for code, name in original.getBestCmap().items():
        assert cm[code] == name
        assert outline(original, name) == outline(desktop, name), name
        assert original["hmtx"][name] == desktop["hmtx"][name]
    assert set(cm) - set(original.getBestCmap()) == expected
    assert spacing(web) == spacing(desktop)
    kern = spacing(desktop)
    paths = {}
    for code in sorted(expected):
        name = cm[code]
        assert outline(desktop, name) == outline(web, name)
        assert desktop["hmtx"][name] == web["hmtx"][name]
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
            for y in range(110, 150):
                for x in range(275, 390):
                    assert not path.contains((x, y)), (style, x, y)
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
        "Armenian additions,",
        len(kern),
        "pairs adjusted,",
        len(paths) ** 2,
        "pairs checked,",
        len(collisions),
        "collisions",
        collisions[:30],
    )
    assert not collisions
