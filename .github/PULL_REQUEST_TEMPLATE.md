## What this changes

<!-- One claim per pull request. Say it in a sentence or two. -->

## Source

<!-- For every new or changed number: link + page/section + exact quote, and its tag (READ, DERIVED or ASSUMED). For ASSUMED, say why this value. -->

| Constant or key | Old | New | Tag | Source (link + page or quote) |
|---|---|---|---|---|
|  |  |  |  |  |

## What moved

<!-- Paste the relevant output of: python3 tools/diff_results.py old.json paper/results.json [--prefix site/] -->

```
```

## Changelog note

<!-- For the maintainer to fold into paper/CHANGELOG.md or site/changelog.json on release. Do not edit those files in the pull request. Say what changed, why, which pages are affected, and (if you want credit) how you would like to be named. -->

## Checklist

- [ ] One claim per pull request.
- [ ] Every new or changed number has a source (link + page or quote) and a READ, DERIVED or ASSUMED tag in the code comment.
- [ ] READ figures added to `sources/MANIFEST.json`.
- [ ] Results regenerated with `make`, not hand-edited; the regenerated `paper/results.json` is committed.
- [ ] No hand edits to generated files (`site/content/`, `site/build/`, `paper/figures/`, `paper/*-TABLES.md`).
- [ ] No change to `site/withdrawn_claims.json`, the verifier's rules or the CI workflow, unless that is the stated purpose and is explained above.
- [ ] `make`, `make check-clean` and `make test` pass.
- [ ] Two consecutive builds are byte-identical.
- [ ] Changelog note included above (do not edit `paper/CHANGELOG.md` or `site/changelog.json` in the pull request), listing the keys that moved.
- [ ] American spelling, plain prose, no win counts.
- [ ] I have the right to license this contribution under MIT (code) and CC BY 4.0 (text, figures, data).

Maintainers run a hostile review and an outside-model review of every pull request, then merge, ask for changes or decline with a reason, and log the outcome in the changelog.
