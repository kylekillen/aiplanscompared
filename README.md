# AI Transition Plans, Reviewed

A Python model of what happens to household income under published plans for an AI transition, and the static website generated from its results.

If AI starts doing the work people are paid for, how do people keep an income? Several AI companies, members of Congress, economists and research groups have published answers. This repository runs eleven of those plans, plus "no plan," through one model of the economy and holds each to the same standard. It shows who gains and who loses across five possible futures and eight example households.

## What the review found, and how far to trust it

**No plan does best everywhere.** Which design looks best depends on how fast the economy grows, how many jobs go, which household you look at and which year you measure.

The plans tested: OpenAI's Public Wealth Fund; Sam Altman's American Equity Fund; Senator Sanders' bill; a citizens' wealth fund (Mark Garman's Citizens' Equity); the triggered tiers in Anthropic's Economic Policy Framework and in an essay by two Google DeepMind economists; a negative income tax; a federal job guarantee; universal basic services; "fully automated luxury communism"; the AI Futures Project's "Plan A" (permits to build AI chips and robots, sold at auction under an international cap); and "Plan G" (taxes on land and natural-resource rents). Each runs in five growth worlds, from one where little changes to one where the economy grows faster than it ever has, and a slow-adoption world run to 2060.

**The review's own choice is a judgment, not a test result.** It is what we call the composite design: a tax on capital income, a tax on land and resource rents, an equal check to every adult, and a wage bridge that pays people who lose their jobs part of the wage they lost. A variant adds an international cap on new AI chips and robots. Nobody proposed the composite design; the review assembled it from parts of published plans. The closest published plan is Altman's American Equity Fund, and the test does not clearly separate the two. What the test supports is narrower than a ranking: a payment to every adult that rises with what capital, land and natural resources earn, plus a wage bridge for people who lose their jobs. It does not settle whether that payment is better collected as taxes or as shares.

**Caveats, in plain words.**

- The five worlds are scenarios, not forecasts. The review puts no odds on any of them.
- Many parameters are ASSUMED, not read from a source. Every constant in the code is tagged, so you can see which.
- The composite design was put together by the review. Its tax rates, start date and wage-bridge size are our choices.
- Whether either tax could actually be collected is uncertain. The model assumes a share escapes, and that share is itself an estimate.
- A cap's safety value is not modeled. Its cost in output is.
- The model was built and written by AI agents with a person directing them, and reviewed by other AI models acting as hostile referees. No outside economist has reviewed it yet.

The full argument, with every figure traced to the results file, is on the site's home page (`site/content/home.md` after a build) and in `paper/TECHNICAL.md`.

## Quick start

Requirements: Python 3.13, `make`, and a POSIX shell (Linux or macOS).

The model needs three files of output from the Plan A authors' online explorer, which this repository does not
redistribute: the explorer asks that it not be shared without the authors' permission, and they have been asked.
Get the files first (details in `paper/data/DATA-SOURCES.md`, section 1):

```sh
python3 tools/fetch_explorer.py --from DIR   # copy them from a folder you have; checks each sha256
python3 tools/fetch_explorer.py              # or regenerate them from the live explorer (needs playwright)
```

Without them `make` stops at once and says how to get them. Then:

```sh
make
```

That one command creates `.venv`, installs the pinned requirements, runs the model to rebuild `paper/results.json` and the figures, builds the site (without audio), runs the verifier and runs the tests. It takes about 3 minutes.

Other targets:

| Command | What it does |
|---|---|
| `make model` | Run the model only; rewrites `paper/results.json` and `paper/figures/` |
| `make site` | Regenerate `site/content/*.md` from `results.json` and build HTML into `site/build/` |
| `make verify` | Run the verifier (`site/verify_site_data.py`) |
| `make test` | Run the test suite (`python -m unittest`) |
| `make explorer` | Check that the three Plan A explorer files are present (`make` runs this first) |
| `make check-clean` | After `make`: fail if the rebuilt `paper/results.json`, figures, tables or `site/content` differ from the committed ones |
| `make sources` | Fetch the source documents and re-check every quoted figure (needs network) |
| `make audio` | Optional narration; needs local text-to-speech and speech-to-text servers and `ffmpeg` |

Two consecutive builds produce byte-identical output.

## What you get

- `paper/results.json`: the single results file. Every figure on the site has a key path in it.
- `paper/figures/`: the charts.
- `paper/*-TABLES.md`: generated tables.
- `paper/TECHNICAL.md`: the technical write-up.
- `site/content/*.md`: the site's pages as Markdown, with every number written as a traced marker (displayed value, key in `results.json`, tag).
- `site/build/`: the static HTML site. Open `site/build/index.html`.
- `site/build/llms.txt` and data files for machine readers, written by `site/build_machine.py`.

## Change an assumption and see what moves

Every model constant is tagged in a code comment as READ (taken from a source), DERIVED (computed) or ASSUMED (our choice). The ASSUMED ones are where reasonable people will disagree. To try a different value:

1. Keep a copy of the current results.

   ```sh
   cp paper/results.json old.json
   ```

2. Change one constant. For example, the wage bridge in the composite design replaces half of a lost wage. In `paper/code/site_arm.py`, in the `SA` dict:

   ```python
   BRIDGE_RHO=0.5,  # ASSUMED ...
   ```

   Change `0.5` to `0.6`.

3. Rerun the model.

   ```sh
   make model
   ```

4. See which keys moved.

   ```sh
   python3 tools/diff_results.py old.json paper/results.json --prefix site/
   ```

   `--prefix` limits the comparison to one part of the results tree; leave it off to compare everything. You should see `site/parameters/BRIDGE_RHO` change and, downstream of it, outcomes for the composite design and its comparisons with other plans.

5. Rebuild the pages and read them.

   ```sh
   make site
   ```

   The verifier runs as part of the build. It checks the pages against the new results, so the site stays consistent with whatever you changed.

6. To put things back: `git checkout paper/ site/` and `rm old.json`.

Where parameters live:

- `SA` dict in `paper/code/site_arm.py` and `paper/code/round2_arm.py`: parameters for the site's figures.
- `CP` dict in `paper/code/compare.py`: parameters for the plan comparison.
- `DEF` dict in `paper/code/planA.py`: growth and permit parameters.

If you think a value is wrong and can show why, please open an issue or a pull request (below).

## Repository map

```
paper/
  code/            the model; entry point code/run_all.py
  data/            input data (third-party; see data/DATA-SOURCES.md)
  results.json     the single results file
  figures/         generated charts
  TECHNICAL.md     technical write-up (generated from TECHNICAL.template.md; edit the template)
  CHANGELOG.md     the model's changelog
  *-TABLES.md      generated tables
site/
  build_content.py   writes site/content/*.md from results.json
  build_site.py      builds HTML into site/build/
  build_machine.py   writes llms.txt and data files
  build_audio.py     optional narration (not built by default)
  verify_site_data.py  the verifier
  site.config.json   site-wide wording
  withdrawn_claims.json  claims that must not reappear
  changelog.json     the site's changelog
sources/
  MANIFEST.json      links and sha256 of each source document the model quotes
  read_checks.json   the last verified quote checks
  fetch_sources.py   fetches the documents and re-checks the quotes
tests/             unit tests (python -m unittest)
tools/             helper scripts (diff_results.py)
Makefile
requirements.txt   pinned dependencies
```

The source documents themselves are not shipped, for copyright reasons. Without them, the model reuses the last verified quote checks in `sources/read_checks.json`. `make sources` fetches the documents from the links in the manifest and searches each quoted figure again; the next `make model` then reads the fetched texts.

## License

- Code: MIT. See `LICENSE`.
- Text, figures and results data: CC BY 4.0. See `LICENSE-TEXT-AND-DATA.md`.
- Third-party documents linked from `sources/MANIFEST.json` and third-party data in `paper/data/` keep their own licenses.

`LICENSING.md` says which license covers which file and gives a suggested attribution line.

## Send a correction

We would rather be corrected than believed.

- **Issues.** Use one of the forms: correct how a plan is described, propose a plan we missed, challenge an assumption, or report a bug. Name the page and the figure; the key in `results.json` is better still.
- **Pull requests.** Read `CONTRIBUTING.md` first. In short: one claim per pull request, a source for every new number, the right tag, results regenerated with `make`, tests passing and a changelog note in the pull request description.

Maintainers review every pull request, then accept it, ask for changes or decline it with a reason, and log the outcome in the changelog. This repository is a published copy of the source the maintainers work in, so an accepted change is usually made in that source and arrives here in the next release commit, which links your pull request. The pull request is then closed, not merged. Accepted corrections are credited if you want credit.

Coding agents: see `AGENTS.md`.
