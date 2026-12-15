"""Build upright and italic weight axes from four compatible masters per style."""
from fontTools import varLib
from fontTools.designspaceLib import DesignSpaceDocument
from fontTools.otlLib.builder import buildStatTable
from fontTools.ttLib import TTFont

from spacing import pair_tables

FAMILY = "Nin Variable"
WEIGHTS = {
    100: "Thin", 200: "ExtraLight", 300: "Light", 400: "Regular", 500: "Medium",
    600: "SemiBold", 700: "Bold", 800: "ExtraBold", 900: "Black",
}
MASTERS = (100, 400, 700, 900)


def style_name(weight, italic):
    if italic and weight == 400:
        return "Italic"
    return WEIGHTS[weight] + (" Italic" if italic else "")


def stem(weight, italic):
    return "Nin-" + style_name(weight, italic).replace(" ", "")

# These punctuation pairs clear at both ends but cross in between. Add
# clearance at the 400 master of the variable fonts so they approach 700
# from the same side. Units are thousandths of an em, by upright / italic.
CLEARANCE = {
    "Regular": {"g՜": 165, "g՞": 165, "×՛": 15, "×՜": 45, "×՞": 45,
                "ø՚": 60, "ø՛": 60, "ø՜": 100, "ø՞": 100},
    "Italic": {"_J": 16, "զ/": 83},
}


def remove_hints(font):
    font["glyf"].removeHinting()
    for tag in ("fpgm", "prep", "cvt "):
        if tag in font:
            del font[tag]
    maxp = font["maxp"]
    maxp.maxZones = 1
    maxp.maxTwilightPoints = maxp.maxStorage = maxp.maxFunctionDefs = 0
    maxp.maxInstructionDefs = maxp.maxStackElements = maxp.maxSizeOfInstructions = 0
    font["head"].flags &= ~0x1C


def kerning(font):
    """Resolve the static kerning lookups, honoring explicit pair exceptions."""
    pairs = {}
    for lookup in font["GPOS"].table.LookupList.Lookup:
        if lookup.LookupType != 2:
            continue
        # First matching subtable wins within a lookup, even for zero.
        found = {}
        for sub in lookup.SubTable:
            if (sub.ValueFormat1, sub.ValueFormat2) != (4, 0):
                raise ValueError("Expected horizontal advance kerning")
            if sub.Format == 1:
                for left, group in zip(sub.Coverage.glyphs, sub.PairSet):
                    for rec in group.PairValueRecord:
                        found.setdefault((left, rec.SecondGlyph), rec.Value1.XAdvance)
            else:
                # The Latin class table follows its individual exceptions.
                for left in sub.Coverage.glyphs:
                    row = sub.Class1Record[sub.ClassDef1.classDefs.get(left, 0)]
                    for right in font.getGlyphOrder():
                        col = sub.ClassDef2.classDefs.get(right, 0)
                        value = row.Class2Record[col].Value1.XAdvance
                        found.setdefault((left, right), value)
        for key, value in found.items():
            if value:
                pairs[key] = pairs.get(key, 0) + value
    return pairs


def match_layout(masters):
    """Give every master the same pair structure, including one-sided pairs."""
    pairs = {weight: kerning(font) for weight, font in masters.items()}
    regular = masters[400]
    cmap = regular.getBestCmap()
    for pair, value in CLEARANCE[regular["name"].getDebugName(2)].items():
        pairs[400][tuple(cmap[ord(ch)] for ch in pair)] = value
    keys = sorted(set().union(*pairs.values()))
    for weight, font in masters.items():
        values = pairs[weight]
        table = font["GPOS"].table
        lookups = table.LookupList.Lookup
        # The 400 master has an extra Armenian-only lookup at the end.
        if weight == 400:
            if len(lookups) != 5 or lookups[-1].LookupType != 2:
                raise ValueError("Unexpected Armenian kerning layout")
            lookups.pop()
            table.LookupList.LookupCount = len(lookups)
            feature = next(r.Feature for r in table.FeatureList.FeatureRecord if r.FeatureTag == "kern")
            feature.LookupListIndex = [0]
            feature.LookupCount = 1
        if [l.LookupType for l in lookups] != [2, 4, 5, 6]:
            raise ValueError("Unexpected Latin positioning layout")
        lookups[0].SubTable = pair_tables(font, {k: values.get(k, 0) for k in keys})
        lookups[0].SubTableCount = len(lookups[0].SubTable)


def build_variable(out, italic):
    masters = {w: TTFont(out / (stem(w, italic) + ".ttf"), recalcTimestamp=False) for w in MASTERS}
    match_layout(masters)
    ds = DesignSpaceDocument()
    ds.addAxisDescriptor(name="Weight", tag="wght", minimum=min(MASTERS), default=400, maximum=max(MASTERS))
    for weight, master in masters.items():
        ds.addSourceDescriptor(font=master, name=str(weight), location={"Weight": weight})
    for weight in WEIGHTS:
        name = style_name(weight, italic)
        ds.addInstanceDescriptor(
            familyName=FAMILY, styleName=name, location={"Weight": weight},
            postScriptFontName="NinVariable-" + name.replace(" ", ""),
        )

    # Retain exact point deltas, including short curve handles. The 400
    # Latin hints were made for a single weight and aren't shared by 700.
    vf, _, _ = varLib.build(ds, optimize=False, exclude=["cvar", "STAT"])
    vf.recalcTimestamp = False
    remove_hints(vf)
    style = style_name(400, italic)
    psname = "NinVariable-" + style
    names = vf["name"]
    revision = names.getDebugName(5).split()[-1]
    for key, value in {
        0: masters[900]["name"].getDebugName(0),
        1: FAMILY, 16: FAMILY, 3: f"{revision};NONE;{psname}",
        4: FAMILY + " " + style, 6: psname,
        25: "NinVariableItalic" if italic else "NinVariable",
    }.items():
        names.setName(value, key, 3, 1, 0x409)
    buildStatTable(vf, [
        dict(tag="wght", name="Weight", values=[
            dict(value=400, name="Regular", flags=2, linkedValue=700),
            *[dict(value=w, name=n) for w, n in WEIGHTS.items() if w != 400],
        ]),
        dict(tag="ital", name="Italic", values=[
            dict(value=1, name="Italic") if italic else
            dict(value=0, name="Roman", flags=2, linkedValue=1)
        ]),
    ], elidedFallbackName="Regular", macNames=False)
    if missing := {g for g in vf.getGlyphOrder() if not vf["gvar"].variations.get(g)}:
        raise ValueError(f"Incompatible masters for {missing}")

    filename = "Nin-VariableItalic" if italic else "Nin-Variable"
    vf.save(out / (filename + ".ttf"))
    vf.flavor = "woff2"
    vf.save(out / (filename + ".woff2"))
    print(filename, "wght 100–900")
    return TTFont(out / (filename + ".ttf"), recalcTimestamp=False)
