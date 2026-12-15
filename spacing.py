"""Optical safety clearances and display kerning for the Armenian script only."""

from fontTools.feaLib.builder import addOpenTypeFeaturesFromString
from fontTools.pens.basePen import BasePen
from fontTools.ttLib import TTFont


class Profile(BasePen):
    """Sample both edges on an 8-unit horizontal grid."""

    def __init__(self, path):
        super().__init__(None)
        self.edges = {}
        path.draw(self)

    def _moveTo(self, point):
        self.start = self.prev = point

    def _lineTo(self, point):
        (x1, y1), (x2, y2) = self.prev, point
        self.prev = point
        if y2 < y1:
            x1, y1, x2, y2 = x2, y2, x1, y1
        if y2 == y1:
            return
        for i in range(int(y1 // 8) + 1, int(y2 // 8) + 1):
            x = x1 + (x2 - x1) * (8 * i - y1) / (y2 - y1)
            lo, hi = self.edges.get(i, (x, x))
            self.edges[i] = (min(x, lo), max(x, hi))

    def _curveToOne(self, p1, p2, p3):
        p0 = self.prev
        for i in range(1, 21):
            t = i / 20
            s = 1 - t
            self._lineTo(
                tuple(
                    a * s**3 + 3 * b * s * s * t + 3 * c * s * t * t + d * t**3
                    for a, b, c, d in zip(p0, p1, p2, p3)
                )
            )

    def _closePath(self):
        self._lineTo(self.start)


def pairs(shapes, italic):
    edges = {c: Profile(p).edges for c, (w, p) in shapes.items()}
    marks = "՚՛՜՝՞՟"
    # Optical exceptions for the first specimen, in units of the 1000-unit em.
    tweaks = (
        {
            "Մե": 7,
            "Խա": -12,
            "շա": -8,
            "Թե": -16,
            "հա": -5,
            "Կա": 6,
            "մի": 7,
            "աղ": -7,
            "ղա": -9,
            "Սր": -11,
            "ւթ": -5,
            "նե": -12,
            "եր": -9,
        }
        if not italic
        else {
            "սր": -13,
            "րա": -4,
            "ահ": -24,
            "հը": -9,
            "ու": -16,
            "վա": -22,
            "ջո": -9,
            "նե": -18,
            "ալ": -17,
            "լի": -5,
            "իք": 9,
            "ւժ": -12,
        }
    )
    result = {}
    for a, (width, shape) in shapes.items():
        for b in shapes:
            p = edges[a]
            q = edges[b]
            # Include neighbouring scanlines so serif tips retain breathing room.
            gaps = [
                width - right + q[i + dy][0] + abs(dy) * 3
                for i, (_, right) in p.items()
                for dy in (-2, -1, 0, 1, 2)
                if i + dy in q
            ]
            floor = 35 if not italic else 33
            safe = round(floor - min(gaps)) if gaps else -110
            adjust = tweaks.get(a + b, 0)
            if b in marks and not a in marks:
                adjust = -42
            if a == "մ" and b not in "եհիլխկվփծճնշձֆ":
                adjust = -45
            if a == "ծ" and b in "ժհծչշկնե":
                adjust = -29 if italic else -9
            if a == "լ" and b not in "լքդըյփպզիկբր":
                adjust = -17
            if a in "ՀԳԹԺԵՃՇՔ" and b in "ացօգոիմսզվ":
                adjust = -14
            if a in "ՍՄՈ" and b in "ոսմաշծքկնփ":
                adjust = -24
            delta = max(adjust, safe)
            if delta:
                result[a + b] = delta
    return result


def kern(font, shapes, italic):
    # Keep the original Latin layout intact. Append a dedicated Armenian lookup.
    mapping = font.getBestCmap()
    values = pairs(shapes, italic)
    rules = [
        f"pos {mapping[ord(a)]} {mapping[ord(b)]} {v};" for (a, b), v in values.items()
    ]
    temp = TTFont()
    temp.setGlyphOrder(font.getGlyphOrder())
    addOpenTypeFeaturesFromString(
        temp, "languagesystem armn dflt; feature kern { " + " ".join(rules) + " } kern;"
    )
    new = temp["GPOS"].table
    table = font["GPOS"].table
    idx = table.LookupList.LookupCount
    table.LookupList.Lookup.extend(new.LookupList.Lookup)
    table.LookupList.LookupCount = len(table.LookupList.Lookup)
    feature = new.FeatureList.FeatureRecord[0]
    feature.Feature.LookupListIndex = [idx + n for n in feature.Feature.LookupListIndex]
    # The stock lookup only contains Latin pairs. Both can share the kern feature.
    features = table.FeatureList.FeatureRecord
    fi = next(i for i, item in enumerate(features) if item.FeatureTag == "kern")
    features[fi].Feature.LookupListIndex.extend(feature.Feature.LookupListIndex)
    features[fi].Feature.LookupCount = len(features[fi].Feature.LookupListIndex)
    script = new.ScriptList.ScriptRecord[0]
    script.Script.DefaultLangSys.FeatureIndex = [fi]
    table.ScriptList.ScriptRecord.append(script)
    table.ScriptList.ScriptRecord.sort(key=lambda script: script.ScriptTag)
    table.ScriptList.ScriptCount = len(table.ScriptList.ScriptRecord)
