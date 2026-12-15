# Nin

![Nin in Armenian and Latin, set in Regular and Italic](specimen.png)

Nin is an open source display serif for Armenian and Latin. Its Armenian letters were drawn to sit alongside the Latin forms of [Instrument Serif](https://github.com/Instrument/instrument-serif). Both scripts share a baseline, a narrow silhouette and a 13° italic.

**[Try Nin online](https://nin-type.vercel.app/)** · **[Download Nin 0.1.2](https://github.com/b4rb13/nin/releases/download/v0.1.2/Nin-0.1.2.zip)** · [All releases](https://github.com/b4rb13/nin/releases) · [Report a letter or spacing issue](https://github.com/b4rb13/nin/issues)

Unzip the download and open `specimen.html` to type your own words offline. No installation is needed for the preview.

**Հայերեն** — [Ներբեռնեք Նին տառատեսակը](https://github.com/b4rb13/nin/releases/download/v0.1.2/Nin-0.1.2.zip) և բացեք սեղմված թղթապանակը։ Տառատեսակը փորձելու համար բացեք `specimen.html` ֆայլը։ Համակարգչում տեղադրելու համար ընտրեք `fonts` թղթապանակի երկու TTF ֆայլերը։

## Desktop

Install **Nin-Regular.ttf** and **Nin-Italic.ttf** from the `fonts` folder.

**Updating Nin?** Close apps that use Nin and replace both styles. On macOS, choose **Replace** if Font Book finds a duplicate. On Windows, you can [uninstall the old fonts](https://support.microsoft.com/en-us/windows/experience/personalization/manage-fonts-in-windows) before installing the new ones. Keep only one copy of each style active.

- **macOS** — Open each TTF in [Font Book](https://support.apple.com/guide/font-book/install-and-validate-fonts-fntbk1000/mac) and select Install.
- **Windows** — Select both TTFs, right-click and choose [Install](https://support.microsoft.com/en-us/office/add-a-font-b7c5f17c-4426-4b53-967f-455339c564c1).
- **Linux** — Install the TTFs in your font manager, or copy them to `~/.local/share/fonts/` and run `fc-cache -f`.

Reopen your desktop app and select **Nin** in the font menu. Use the Italic command to switch styles. For editable Word or Excel files, give collaborators the fonts too. For fixed layouts, export a PDF and check its embedded fonts.

## Web

Copy `fonts/nin.css` and the two WOFF2 files into the same folder on your site. Include `OFL.txt` with your distribution.

```html
<link rel="stylesheet" href="/fonts/nin.css">
<h1 lang="hy">Մեր <em>սրահը</em></h1>
```

```css
h1 {
  font-family: "Nin", serif;
  font-weight: 400;
  font-size: clamp(48px, 8vw, 120px);
  line-height: 1.15;
  font-kerning: normal;
}
```

Start with normal letter spacing. Check ascenders and descenders on adjacent lines. Nin is intended for headlines and large text.

## Native apps

Bundle the TTF files and `OFL.txt` with your app. The family name is `Nin`. The PostScript names are `Nin-Regular` and `Nin-Italic`. Both styles use weight 400.

- **iOS** — [Register the font files in your app bundle](https://developer.apple.com/documentation/uikit/adding-a-custom-font-to-your-app). In SwiftUI, use `.font(.custom("Nin-Italic", size: 52))`.
- **Android** — Copy the TTFs into `res/font/` as `nin_regular.ttf` and `nin_italic.ttf`. Define a [font family resource](https://developer.android.com/develop/ui/views/text-and-emoji/fonts-in-xml) with normal and italic entries.
- **Flutter** — Declare both files in `pubspec.yaml` under the same `Nin` family. Set `style: italic` for the second asset.

## Coverage and status

Nin covers 86 Armenian characters in both styles, including 38 capitals, 38 lowercase letters, և, punctuation and ֏. Version 0.1.2 revises Թ, թ, տ and ռ. Latin coverage follows the Instrument Serif Latin web subset. Nin has no bold weight. Historical characters and the full Latin Extended repertoire are outside this release.

The Armenian forms and spacing are open for feedback. For an issue, please include the exact text, style, size, operating system, app and a screenshot. See [BUILD.md](BUILD.md) for the source, tests and release process.

## Credits and license

The Armenian outlines are original to Nin. The Latin outlines come from [Instrument Serif](https://github.com/Instrument/instrument-serif), copyright 2022 The Instrument Serif Project Authors. The two source subsets are from [@fontsource/instrument-serif 5.3.1](https://www.npmjs.com/package/@fontsource/instrument-serif/v/5.3.1).

Nin is released under the [SIL Open Font License 1.1](OFL.txt). You may use it in personal and commercial work, embed it, modify it and distribute it under the license terms. Keep the license and copyright notices with distributed fonts. The fonts cannot be sold by themselves. See the [OFL FAQ](https://openfontlicense.org/ofl-faq/).
