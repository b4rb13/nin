# Nin

![Nin in Armenian and Latin, set in Regular and Italic](specimen.png)

Nin is an open source display serif for Armenian and Latin. Its Armenian letters were drawn to sit alongside the Latin forms of [Instrument Serif](https://github.com/Instrument/instrument-serif). Both scripts share a baseline, a narrow silhouette and a 13° italic.

**[Try Nin online](https://nin-type.vercel.app/)** · **[Download Nin 0.4.0](https://github.com/b4rb13/nin/releases/download/v0.4.0/Nin-0.4.0.zip)** · [All releases](https://github.com/b4rb13/nin/releases) · [Report a letter or spacing issue](https://github.com/b4rb13/nin/issues)

**Nin Variable** lets you choose any weight from Thin (100) to Black (900) in upright and italic. Open [All weights](https://nin-type.vercel.app/#playground?style=family) to see all 18 styles. Click a sample to fine-tune it with the slider, or [compare two weights](https://nin-type.vercel.app/#playground?style=compare&weight=100&other=900) side by side.

Unzip the download and open `specimen.html` to try the weight slider offline without installing the fonts.

**Հայերեն** — [Ներբեռնեք Նին 0.4.0 տառատեսակը](https://github.com/b4rb13/nin/releases/download/v0.4.0/Nin-0.4.0.zip) և բացեք սեղմված թղթապանակը։ Տառատեսակը փորձելու համար բացեք `specimen.html` ֆայլը։ Nin Variable-ի 0.4.0 տարբերակից սկսած՝ կարող եք ընտրել տառերի թավության ցանկացած աստիճան՝ 100-ից մինչև 900, ինչպես ուղիղ, այնպես էլ շեղ տառերի համար։

## Desktop

Choose the files for your apps in the `fonts` folder. The two families can be installed side by side.

- **Nin Variable** — Install `Nin-Variable.ttf` and `Nin-VariableItalic.ttf`. Select **Nin Variable** in an app with variable font controls and adjust Weight.
- **Nin** — For apps with standard Bold and Italic buttons, install `Nin-Regular.ttf`, `Nin-Italic.ttf`, `Nin-Bold.ttf` and `Nin-BoldItalic.ttf`.
- **Other static weights** — Install the upright and italic TTFs you need, such as `Nin-Thin.ttf` and `Nin-ThinItalic.ttf`. Some apps list each pair under a separate family name such as **Nin Thin**.

**Updating Nin?** Close apps that use Nin and replace any previously installed styles. On macOS, choose **Replace** if Font Book finds a duplicate. On Windows, you can [uninstall the old fonts](https://support.microsoft.com/en-us/windows/experience/personalization/manage-fonts-in-windows) before installing the new ones. Keep only one copy of each style active.

- **macOS** — Open each TTF in [Font Book](https://support.apple.com/guide/font-book/install-and-validate-fonts-fntbk1000/mac) and select Install.
- **Windows** — Select your TTFs, right-click and choose [Install](https://support.microsoft.com/en-us/office/add-a-font-b7c5f17c-4426-4b53-967f-455339c564c1).
- **Linux** — Install the TTFs in your font manager, or copy them to `~/.local/share/fonts/` and run `fc-cache -f`.

Reopen your desktop app after installation. For editable Word or Excel files, give collaborators the fonts too. For fixed layouts, export a PDF and check its embedded fonts.

## Web

Copy `fonts/nin-variable.css`, `Nin-Variable.woff2` and `Nin-VariableItalic.woff2` into the same folder on your site. Include `OFL.txt` with your distribution.

```html
<link rel="stylesheet" href="/fonts/nin-variable.css">
<h1 lang="hy">Մեր <em>սրահը</em></h1>
```

```css
h1 {
  font-family: "Nin Variable", serif;
  font-weight: 537;
  font-size: clamp(48px, 8vw, 120px);
  line-height: 1.15;
  font-kerning: normal;
}

h1 strong { font-weight: 700; }
```

For the static styles, use `fonts/nin.css` with the 18 static WOFF2 files and `font-family: "Nin", serif`. Start with normal letter spacing. Check ascenders and descenders on adjacent lines. Nin is intended for headlines and large text. Thin is best at large sizes.

## Native apps

Bundle the TTF files and `OFL.txt` with your app. The variable family uses PostScript names `NinVariable-Regular` and `NinVariable-Italic` with a `wght` axis from 100 to 900. For the static family `Nin`, use these names and style settings.

| Weight | Upright | Italic |
| --- | --- | --- |
| 100 | `Nin-Thin` | `Nin-ThinItalic` |
| 200 | `Nin-ExtraLight` | `Nin-ExtraLightItalic` |
| 300 | `Nin-Light` | `Nin-LightItalic` |
| 400 | `Nin-Regular` | `Nin-Italic` |
| 500 | `Nin-Medium` | `Nin-MediumItalic` |
| 600 | `Nin-SemiBold` | `Nin-SemiBoldItalic` |
| 700 | `Nin-Bold` | `Nin-BoldItalic` |
| 800 | `Nin-ExtraBold` | `Nin-ExtraBoldItalic` |
| 900 | `Nin-Black` | `Nin-BlackItalic` |

- **iOS** — [Register the font files in your app bundle](https://developer.apple.com/documentation/uikit/adding-a-custom-font-to-your-app). In SwiftUI, use `.font(.custom("Nin-Italic", size: 52))`.
- **Android** — Copy the TTFs into `res/font/` as `nin_regular.ttf` and `nin_italic.ttf`. Define a [font family resource](https://developer.android.com/develop/ui/views/text-and-emoji/fonts-in-xml) with normal and italic entries.
- **Flutter** — Declare your chosen static files in `pubspec.yaml` under the same `Nin` family. Set each weight according to the table and use `style: italic` for each italic asset.

## Coverage and status

Every weight covers 86 Armenian characters, including 38 capitals, 38 lowercase letters, և, punctuation and ֏. Latin coverage follows the Instrument Serif Latin web subset. Historical characters and the full Latin Extended repertoire are outside this release.

The Armenian forms and spacing are open for feedback. For an issue, please include the exact text, style, size, operating system, app and a screenshot. See [BUILD.md](BUILD.md) for the source, tests and release process.

## Credits and license

The Armenian outlines are original to Nin. The 400 Latin outlines and the basis for the 700 adaptations come from [Instrument Serif](https://github.com/Instrument/instrument-serif), copyright 2022 The Instrument Serif Project Authors. The two source subsets are from [@fontsource/instrument-serif 5.3.1](https://www.npmjs.com/package/@fontsource/instrument-serif/v/5.3.1).

Nin is released under the [SIL Open Font License 1.1](OFL.txt). You may use it in personal and commercial work, embed it, modify it and distribute it under the license terms. Keep the license and copyright notices with distributed fonts. The fonts cannot be sold by themselves. See the [OFL FAQ](https://openfontlicense.org/ofl-faq/).
