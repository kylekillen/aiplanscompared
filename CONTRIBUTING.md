# Contributing

Thank you for checking our work. This project models how household income fares under published plans for an AI transition. Its value depends on every number being traceable to a source or clearly marked as our assumption. The rules below exist to keep it that way.

The code is always our current best model, awaiting further improvements from users.

## Before you start

- For anything larger than a typo, open an issue first, using one of the forms. It is cheaper to agree on the claim before anyone writes code.
- Get the Plan A explorer files (`python3 tools/fetch_explorer.py`, see `paper/data/DATA-SOURCES.md`), then run `make` once on a clean checkout and confirm it passes. If it does not, file a bug.

## What a good change looks like

1. **One claim per pull request.** One corrected plan description, one changed constant, one fixed bug. If your change needs a second claim to make sense, open two pull requests and say which depends on which.
2. **A source for every new or changed number.** Give a link and the page, section or exact quote. "Common knowledge" is not a source. If there is no source, the number is an assumption and must say so.
3. **The right tag.** Every constant carries a comment tag:
   - `READ`: taken from a source. The comment names the source, and the figure is added to `sources/MANIFEST.json` so `make sources` can re-check the quote.
   - `DERIVED`: computed from other values. The comment says how.
   - `ASSUMED`: our choice. The comment says why this value and not another.
4. **Regenerate, do not hand-edit.** Run `make`. Commit the regenerated `paper/results.json`, figures, tables and site content that the build produces. Never edit those files by hand.
5. **Edit the generator, not the output.** Site pages in `site/content/` are written by `site/build_content.py` from `results.json`. To change wording, change the generator or `site/site.config.json`.
6. **Tests pass.** `make` runs the verifier and the tests. `make check-clean` must pass after you commit, which means the committed `results.json` is exactly what the code produces.
7. **Reproducible.** Two consecutive builds must be byte-identical. Do not add randomness without a fixed seed, timestamps or anything that depends on the machine.
8. **A changelog note in the pull request description.** Do not edit `paper/CHANGELOG.md` or `site/changelog.json`: another release may land first, and the two would conflict. Say in the description what changed, why, and the source. If figures on the site moved, say which (`tools/diff_results.py` lists the keys). The maintainers write and number the entry.

## How review works

Every pull request goes through the same process:

1. A maintainer runs a **hostile review**: a deliberate attempt to break the change, check its source and find what it moves that the author did not mention.
2. A maintainer runs an **outside-model review**: the change is read by an AI model from a different developer than the one that built the model, to catch errors the first review shares with the original work.
3. The maintainers then do one of three things:
   - **accept** it (see below for how it lands),
   - **ask for changes**, saying what and why, or
   - **decline** it, with a reason.
4. The outcome, including declines and their reasons, is logged in the changelog.

This repository is a published copy of the source the maintainers work in, so an accepted change is usually made in that source and arrives here in the next release commit, which links your pull request. The pull request is then closed, not merged.

An accepted change becomes part of the model. The code is always our current best model, awaiting further improvements from users. Being accepted does not mean the maintainers endorse every implication of the change; it means the change survived review and is better supported than what it replaced.

## What will be declined

- **Unsourced numbers.** A new or changed figure with no link and quote, or an assumption not tagged ASSUMED.
- **Hand-edited results.** Any change to `paper/results.json`, figures, generated tables or `site/content/` that the build does not reproduce. `make check-clean` catches this.
- **Edits to generated files** instead of their generators.
- **Scope creep.** Several unrelated claims in one pull request, reformatting of unrelated code, or new features bundled with a correction.
- **Weakening the checks.** Changes that loosen the verifier, remove an entry from `site/withdrawn_claims.json` without a changelog note and a reason, or alter the CI workflow, unless that is the stated purpose of the pull request and it is argued on its own.
- **Win counts.** Tallies of how many worlds or households a plan "wins." The site does not rank plans that way, because the count depends on which worlds and households we happened to choose.
- **Advocacy.** Text that argues for a plan beyond what the model shows.

## Style

- American spelling.
- Write for a cold reader: someone who has not read the rest of the site and does not know the jargon. Define terms on first use. Plain, direct sentences.
- No marketing voice. No "groundbreaking," "robust," "comprehensive."
- Say "scenario" or "world," never "forecast," for the growth paths.
- Keep our judgments separate from what the test shows, and label which is which.
- Every number on a site page is a traced marker with a key in `results.json` and a tag. The verifier fails the build if one is not.

## Running the checks

```sh
make             # full build, verifier and tests
make check-clean # committed results.json matches the code
make test        # tests only
```

## Licensing of contributions

By submitting a contribution you agree that code is licensed under MIT and text, figures and data under CC BY 4.0, as described in `LICENSING.md`. Only contribute material you have the right to license this way. Do not commit copies of copyrighted source documents; link to them in `sources/MANIFEST.json` instead.

## Conduct

This project follows the Code of Conduct in `CODE_OF_CONDUCT.md`.
