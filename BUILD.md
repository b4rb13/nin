# Building Nin

Use Python 3.12 and run the following commands from the repository root.

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python build.py
.venv/bin/python check.py
```

The two Latin source subsets live in `source/`. The build uses their original letterforms and metrics. `build.py` draws Armenian outlines on a 1000-unit grid, combines strokes with Skia PathOps, converts the curves to quadratic outlines and adds them to the TrueType fonts. The cursive drawings use a separate design before slanting. `spacing.py` samples each outline, applies optical exceptions and writes an Armenian OpenType kerning lookup.

The output lives in `fonts/`. `check.py` compares the desktop and web fonts, checks family and style linking, verifies the Latin outlines against the source and checks every Armenian pair for overlap with kerning enabled.

On macOS, `swift check-macos.swift` registers both local TTFs for the current process only, checks the family and style and shapes a bilingual sample in Core Text. Open `specimen.html` to review both styles in a browser. Before release, inspect real Armenian words and punctuation at multiple sizes.

## Playground

Run `node site/build.mjs` from the repository root, then `python3 -m http.server 5177 --directory public` and open [localhost](http://localhost:5177). The static site uses the checked-in Nin webfonts and a local [DM Sans](https://github.com/googlefonts/dm-fonts) Latin subset for controls. The license for the subset is in `site/DM-Sans-OFL.txt`.

After rebuilding the fonts, run `.venv/bin/python site/extract.py` and commit `site/outlines.json` alongside them. The website build checks the webfont hashes against the exported outlines. The download links point to the GitHub release matching `VERSION`. The web build leaves the offline specimen and ZIP untouched.

## Releases

1. Update `VERSION`, `CHANGELOG.md` and the download links in `README.md`. The release format is major.minor.patch. Font revisions use one minor digit and two patch digits. For example, release 0.1.0 uses OpenType revision 0.100.
2. Rebuild and test both styles. Refresh `specimen.png` from the specimen header if the design changes. Run `.venv/bin/python package.py` to assemble the checked fonts and license into a ZIP and write SHA-256 sums under `dist/`.
3. Check the extracted ZIP offline. Commit source and font outputs together, then publish a matching GitHub release from that commit with the ZIP and checksum file. The GitHub source archive contains the build scripts and Latin inputs.
4. Give each new build a new version and tag so projects can keep using their chosen version.
