"""Keep Latin shaping and attach the appropriate master's spacing."""
from fontTools.ttLib.tables import otTables
from fontTools.otlLib.builder import buildPairPosGlyphs, buildValue


def add_armenian_script(table):
    # Both scripts share kern, while the mark features remain Latin-only.
    script = otTables.ScriptRecord()
    script.ScriptTag = "armn"
    script.Script = otTables.Script()
    script.Script.LangSysRecord = []
    script.Script.LangSysCount = 0
    lang = script.Script.DefaultLangSys = otTables.LangSys()
    lang.ReqFeatureIndex = 0xFFFF
    lang.FeatureIndex = [i for i, feature in enumerate(table.FeatureList.FeatureRecord)
                         if feature.FeatureTag == "kern"]
    lang.FeatureCount = len(lang.FeatureIndex)
    table.ScriptList.ScriptRecord.append(script)
    table.ScriptList.ScriptRecord.sort(key=lambda r: r.ScriptTag)
    table.ScriptList.ScriptCount = len(table.ScriptList.ScriptRecord)


def pair_tables(font, kerning):
    pairs = {pair: (buildValue({"XAdvance": round(v)}), None)
             for pair, v in kerning.items()}
    return buildPairPosGlyphs(pairs, font.getReverseGlyphMap())


def master_layout(font, kerning, widths):
    # Complete masters contain both scripts, so replace the Latin 400 pairs.
    table = font["GPOS"].table
    pair_lookup, = [lookup for lookup in table.LookupList.Lookup if lookup.LookupType == 2]
    pair_lookup.SubTable = pair_tables(font, kerning)
    pair_lookup.SubTableCount = len(pair_lookup.SubTable)
    add_armenian_script(table)

    # Keep mark attachment points centered on the new bases. Spread
    # ligature anchors across the new advance in component order.
    for lookup in table.LookupList.Lookup:
        for sub in lookup.SubTable:
            if lookup.LookupType == 4:
                for n, base in zip(sub.BaseCoverage.glyphs, sub.BaseArray.BaseRecord):
                    for anchor in base.BaseAnchor:
                        if anchor:
                            anchor.XCoordinate += round((widths[n] - font["hmtx"][n][0]) / 2)
            if lookup.LookupType == 5:
                for n, lig in zip(sub.LigatureCoverage.glyphs, sub.LigatureArray.LigatureAttach):
                    for component in lig.ComponentRecord:
                        for anchor in component.LigatureAnchor:
                            if anchor:
                                anchor.XCoordinate = round(anchor.XCoordinate * widths[n] / font["hmtx"][n][0])


def kern(font, values):
    if not values:
        return
    mapping = font.getBestCmap()
    named = {(mapping[ord(a)], mapping[ord(b)]): v for (a, b), v in values.items()}
    table = font["GPOS"].table
    lookup = otTables.Lookup()
    lookup.LookupType = 2
    lookup.LookupFlag = 0
    lookup.SubTable = pair_tables(font, named)
    lookup.SubTableCount = len(lookup.SubTable)
    feature = next(r.Feature for r in table.FeatureList.FeatureRecord if r.FeatureTag == "kern")
    feature.LookupListIndex.append(len(table.LookupList.Lookup))
    feature.LookupCount = len(feature.LookupListIndex)
    table.LookupList.Lookup.append(lookup)
    table.LookupList.LookupCount = len(table.LookupList.Lookup)
    add_armenian_script(table)
