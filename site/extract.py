"""Export the actual quadratic outlines for the interactive glyph inspector.

Run with the repository's font build dependencies after regenerating Nin.
No Python dependencies are required by the static site at runtime.
"""
import json
from hashlib import sha256
from pathlib import Path
from unicodedata import category, name

from fontTools.ttLib import TTFont

root = Path(__file__).resolve().parents[1]
out = {"hashes": {}, "letters": {}}
styles = ("Regular", "Italic", "Bold", "BoldItalic")
for style in styles:
    path = root / "fonts" / f"Nin-{style}.woff2"
    out["hashes"][path.name] = sha256(path.read_bytes()).hexdigest()
    f = TTFont(path)
    assert f["head"].unitsPerEm == 1000
    for code, glyphname in sorted(f.getBestCmap().items()):
        ch = chr(code)
        if category(ch)[0] in "ZC" or category(ch) == "Mn":
            continue
        entry = out["letters"].setdefault(ch, [name(ch)])
        glyph = f["glyf"][glyphname]
        points, ends, flags = glyph.getCoordinates(f["glyf"])
        contours = []
        start = 0
        for last in ends:
            contour = []
            for i in range(start, last + 1):
                x, y = points[i]
                contour.extend((round(x), round(y), flags[i] & 1))
            contours.append(contour)
            start = last + 1
        entry.append([f["hmtx"][glyphname][0], contours])

for style in ("Variable", "VariableItalic"):
    path = root / "fonts" / f"Nin-{style}.woff2"
    out["hashes"][path.name] = sha256(path.read_bytes()).hexdigest()

for name, regular, italic, bold, bold_italic in out["letters"].values():
    # The inspector interpolates corresponding points between the masters.
    for light, heavy in ((regular, bold), (italic, bold_italic)):
        assert [c[2::3] for c in light[1]] == [c[2::3] for c in heavy[1]], name
print(len(out["letters"]), "visible characters in", len(styles), "styles")
(root / "site" / "outlines.json").write_text(
    json.dumps(out, ensure_ascii=False, separators=(",", ":")) + "\n"
)
