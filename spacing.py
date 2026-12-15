"""Append the Armenian UFO kerning pairs to the existing Latin layout."""
from fontTools.feaLib.builder import addOpenTypeFeaturesFromString
from fontTools.ttLib import TTFont


def kern(font, values):
    mapping = font.getBestCmap()
    if not values:
        return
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
