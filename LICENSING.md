# Licensing

This repository uses two licenses: one for code, one for everything else we wrote or produced. Material by third parties keeps its own license.

## Which license covers which file

| Files | License | Full text |
|---|---|---|
| Code: `paper/code/`, `site/*.py`, `sources/fetch_sources.py`, `tests/`, `tools/`, `Makefile`, `.github/` | MIT | `LICENSE` |
| Text: `paper/*.md` (including `TECHNICAL.md`, `CHANGELOG.md` and the generated tables), `site/content/`, the site's text and pages in `site/build/`, `README.md` and the other documentation | CC BY 4.0 | `LICENSE-TEXT-AND-DATA.md` |
| Figures: `paper/figures/` and images on the site | CC BY 4.0 | `LICENSE-TEXT-AND-DATA.md` |
| Results data: `paper/results.json`, and the metadata in `sources/MANIFEST.json` and `sources/read_checks.json` | CC BY 4.0 | `LICENSE-TEXT-AND-DATA.md` |
| Source documents linked from `sources/MANIFEST.json` | Their publishers' terms. Not included in this repository. | — |
| Third-party data in `paper/data/` | Their own licenses | `paper/data/DATA-SOURCES.md` |

Short quotations from source documents that appear in the site text and in `sources/read_checks.json` are included for commentary and verification; their copyright stays with their authors.

If a file is not listed and contains code, treat it as MIT; otherwise treat it as CC BY 4.0, unless it comes from a third party.

## What each license lets you do

**MIT (code).** You may use, copy, modify, merge, publish, distribute, sublicense and sell the code, for any purpose. The one condition: keep the copyright notice and the license text with any substantial copy. The code comes with no warranty.

**CC BY 4.0 (text, figures, results data).** You may share (copy and redistribute in any medium or format) and adapt (remix, transform and build on) the material for any purpose, including commercially. The conditions:

- **Attribution.** Credit the source, link to the license, and keep any copyright and disclaimer notices.
- **Indicate changes.** If you changed the material, say so.
- **No additional restrictions.** You may not apply legal terms or technical measures that stop others from doing what the license permits.

The material comes with no warranty. The full legal code in `LICENSE-TEXT-AND-DATA.md` governs; this summary does not replace it.

## Suggested attribution

> "AI Transition Plans, Reviewed" by Kyle Killen and Claude, licensed under CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/). Source: https://github.com/kylekillen/aiplanscompared. Changes: [describe, or "none"].

When you cite a specific figure, giving its key in `paper/results.json` and the commit you used lets others check it.

## Contributions

By submitting a contribution, you agree that it is licensed under MIT (code) and CC BY 4.0 (everything else), as above.
