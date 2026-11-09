# Font licences

All seven bundled font families use the **SIL Open Font License 1.1 (OFL)**.
The full copyright notices and licence terms are retained in the files linked
below. Source: the Google Fonts `google/fonts` repository. The OFL permits
commercial use and redistribution with its licence and copyright notices.

| Family | Bundled styles | Licence | Google Fonts source |
|---|---|---|---|
| Barlow | Light, Regular, Medium, SemiBold, Bold | [OFL 1.1](OFL-barlow.txt) | [google/fonts/ofl/barlow](https://github.com/google/fonts/tree/main/ofl/barlow) |
| Barlow Condensed | Light, Medium | [OFL 1.1](OFL-barlowcondensed.txt) | [google/fonts/ofl/barlowcondensed](https://github.com/google/fonts/tree/main/ofl/barlowcondensed) |
| Lato | Light, Regular, Italic, Bold, Black | [OFL 1.1](OFL-lato.txt) | [google/fonts/ofl/lato](https://github.com/google/fonts/tree/main/ofl/lato) |
| Libre Baskerville | Regular, Italic | [OFL 1.1](OFL-librebaskerville.txt) | [google/fonts/ofl/librebaskerville](https://github.com/google/fonts/tree/main/ofl/librebaskerville) |
| Share Tech Mono | Regular | [OFL 1.1](OFL-sharetechmono.txt) | [google/fonts/ofl/sharetechmono](https://github.com/google/fonts/tree/main/ofl/sharetechmono) |
| Kalam | Regular | [OFL 1.1](OFL-kalam.txt) | [google/fonts/ofl/kalam](https://github.com/google/fonts/tree/main/ofl/kalam) |
| Varela Round | Regular | [OFL 1.1](OFL-varelaround.txt) | [google/fonts/ofl/varelaround](https://github.com/google/fonts/tree/main/ofl/varelaround) |

## Compatibility filenames

`../fonts_compat/` contains the same OFL font files under the historic filenames
expected by the generators. These filenames do not identify the fonts inside:

| Compatibility filename | Actual font |
|---|---|
| `segoeuil.ttf` | Barlow Light |
| `segoeui.ttf` | Barlow Regular |
| `segoeuib.ttf` | Barlow SemiBold |
| `bahnschrift.ttf` | Barlow Condensed Medium |
| `andara.ttf`, `Candara.ttf` | Lato Light |
| `arial.ttf`, `corbel.ttf` | Lato Regular |
| `arialbd.ttf` | Lato Bold |
| `ariblk.ttf` | Lato Black |
| `constan.ttf`, `georgia.ttf` | Libre Baskerville Regular |
| `georgiai.ttf` | Libre Baskerville Italic |
| `consola.ttf`, `consolab.ttf` | Share Tech Mono Regular |
| `segoesc.ttf` | Kalam Regular |
| `arlrdbd.ttf` | Varela Round Regular |

The R05 legacy generator's `res/font/db_mono.ttf` is copied from
`fonts_compat/consola.ttf` (Share Tech Mono). The current minimal R05 has no
embedded font. Hand-drawn bitmap digits in R07 are original code patterns.
WFF `SYNC_TO_DEVICE` and `MONOSPACE` remain device fonts, supplied by Wear OS.
