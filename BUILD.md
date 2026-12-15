# Building Nin

Use Python 3.12 and run the following commands from the repository root.

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python build.py
.venv/bin/python check.py
```

The editable Armenian 400 masters are `source/Nin-Armenian-Regular.ufo` and `source/Nin-Armenian-Italic.ufo`. Open either in [Fontra](https://fontra.xyz/) to edit its outlines, advances and individual kerning pairs. Keep the 1000-unit grid. Both italic masters already include their slant. The space in each UFO is for previewing words in the editor.

`build.py` reads the 86 Armenian drawings from each 400 UFO and combines them with the matching Instrument Serif Latin subset in `source/`. The Latin subset supplies the original Latin outlines, spacing and space character. `spacing.py` appends the Armenian kerning pairs from the UFO. The original procedural drawings remain available in [v0.1.0](https://github.com/b4rb13/nin/tree/v0.1.0).

The independent weight 700 masters are `source/Nin-Bold.ufo` and `source/Nin-BoldItalic.ufo`. Each contains 306 glyphs, including the Latin adaptations, Armenian letters, composites, ligatures and combining marks, as well as its own kerning. You can edit these directly in Fontra. Their first drawings were derived from the corresponding 400 shapes, widening the stems more than the fine strokes and adjusting the spacing, openings and joins. Editing the 400 sources does not automatically change the 700s.

The builder takes the glyph order, character mapping and substitution rules from the existing family. For each bold face it replaces all outlines, metrics and kerning from the UFO, adjusts Latin mark attachment and discards hinting instructions specific to the 400 drawings.

`variable.py` then builds the upright and italic Nin Variable fonts from those same masters. Each has a linear `wght` axis from 400 to 700. Keep corresponding glyphs compatible across the two weights, including contour order, start points, on-curve flags and composite structure. The glyph inspector uses these same point correspondences. The builder resolves class kerning and individual exceptions into corresponding pairs at both ends, with extra clearance for 11 punctuation pairs that would otherwise cross at intermediate weights. The four static styles retain their original spacing.

The output lives in `fonts/`. `check.py` compares the desktop and web fonts, checks family and style linking, verifies the 400 Latin outlines against the source and checks every Armenian pair plus all visible character pairs in the bolds for overlap with kerning enabled. It also checks the variable endpoints against their static masters and tests outlines, kerning and Armenian spacing at seven intermediate weights in each style.

On macOS, `swift check-macos.swift` registers all six local TTFs for the current process only, checks family and style switching from Regular and shapes a bilingual sample at multiple weights in Core Text. Open `specimen.html` to review the variable fonts in a browser. Before release, inspect real Armenian words and punctuation at multiple sizes.

## Playground

Run `node site/build.mjs` from the repository root, then `python3 -m http.server 5177 --directory public` and open [localhost](http://localhost:5177). The static site uses the checked-in Nin webfonts and a local [DM Sans](https://github.com/googlefonts/dm-fonts) Latin subset for controls. The license for the subset is in `site/DM-Sans-OFL.txt`.

After rebuilding the fonts, run `.venv/bin/python site/extract.py` and commit `site/outlines.json` alongside them. The website build checks the webfont hashes against the exported outlines. The download links point to the GitHub release matching `VERSION`. To preview before publishing, run `.venv/bin/python package.py` and then `node site/build.mjs --local` to serve the local ZIP instead. The web build leaves the offline specimen and ZIP untouched.

## Releases

1. Update `VERSION`, `CHANGELOG.md` and the download links in `README.md`. The release format is major.minor.patch. Font revisions use one minor digit and two patch digits. For example, release 0.1.0 uses OpenType revision 0.100.
2. Rebuild and test all four static styles and both variable fonts. Refresh `specimen.png` from the specimen header if the design changes. Run `.venv/bin/python package.py` to assemble the checked fonts and license into a ZIP and write SHA-256 sums under `dist/`.
3. Check the extracted ZIP offline. Commit source and font outputs together, then publish a matching GitHub release from that commit with the ZIP and checksum file. The GitHub source archive contains the build scripts, editable Armenian masters and Latin inputs.
4. Give each new build a new version and tag so projects can keep using their chosen version.
