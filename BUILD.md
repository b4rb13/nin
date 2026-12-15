# Building Nin

Use Python 3.12 and run the following commands from the repository root.

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python build.py
.venv/bin/python check.py
```

The editable Armenian masters are `source/Nin-Armenian-Regular.ufo` and `source/Nin-Armenian-Italic.ufo`. Open either in [Fontra](https://fontra.xyz/) to edit its outlines, advances and individual kerning pairs. Keep the 1000-unit grid. The Italic master already includes its slant. The space in each UFO is for previewing words in the editor.

`build.py` reads the 86 Armenian drawings from each UFO and combines them with the matching Instrument Serif Latin subset in `source/`. The Latin subset supplies the original Latin outlines, spacing and space character. `spacing.py` appends the Armenian kerning pairs from the UFO. The original procedural drawings remain available in [v0.1.0](https://github.com/b4rb13/nin/tree/v0.1.0).

The output lives in `fonts/`. `check.py` compares the desktop and web fonts, checks family and style linking, verifies the Latin outlines against the source and checks every Armenian pair for overlap with kerning enabled.

On macOS, `swift check-macos.swift` registers both local TTFs for the current process only, checks the family and style and shapes a bilingual sample in Core Text. Open `specimen.html` to review both styles in a browser. Before release, inspect real Armenian words and punctuation at multiple sizes.

## Playground

Run `node site/build.mjs` from the repository root, then `python3 -m http.server 5177 --directory public` and open [localhost](http://localhost:5177). The static site uses the checked-in Nin webfonts and a local [DM Sans](https://github.com/googlefonts/dm-fonts) Latin subset for controls. The license for the subset is in `site/DM-Sans-OFL.txt`.

After rebuilding the fonts, run `.venv/bin/python site/extract.py` and commit `site/outlines.json` alongside them. The website build checks the webfont hashes against the exported outlines. The download links point to the GitHub release matching `VERSION`. The web build leaves the offline specimen and ZIP untouched.

## Releases

1. Update `VERSION`, `CHANGELOG.md` and the download links in `README.md`. The release format is major.minor.patch. Font revisions use one minor digit and two patch digits. For example, release 0.1.0 uses OpenType revision 0.100.
2. Rebuild and test both styles. Refresh `specimen.png` from the specimen header if the design changes. Run `.venv/bin/python package.py` to assemble the checked fonts and license into a ZIP and write SHA-256 sums under `dist/`.
3. Check the extracted ZIP offline. Commit source and font outputs together, then publish a matching GitHub release from that commit with the ZIP and checksum file. The GitHub source archive contains the build scripts, editable Armenian masters and Latin inputs.
4. Give each new build a new version and tag so projects can keep using their chosen version.
