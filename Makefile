# One command for a stranger:  make
# It creates .venv with the pinned requirements, runs the model (paper/results.json, figures, tables), builds the site
# without audio into site/build/, runs the verifier and the tests.  About three minutes on a laptop.

PYTHON ?= $(shell command -v python3.13 2>/dev/null || command -v python3)
VENV   := .venv
PY     := $(CURDIR)/$(VENV)/bin/python

.PHONY: all explorer venv model site verify test check-clean sources audio clean

all: explorer venv model site test

# The model needs three files of output from the Plan A authors' explorer, which this repository does not redistribute
# (paper/data/DATA-SOURCES.md, section 1). Get them first: python3 tools/fetch_explorer.py --from DIR, or without --from to
# regenerate them from the live explorer.
EXPLORER := paper/data/explorer_planA_dump.json paper/data/explorer_sigma_sweep.json paper/data/explorer_sigma_detail.json
explorer:
	@missing=""; for f in $(EXPLORER); do [ -f "$$f" ] || missing="$$missing $$f"; done; \
	if [ -n "$$missing" ]; then \
	  echo "Missing the Plan A explorer files:$$missing"; \
	  echo "They are not in this repository (the authors have not yet agreed to their redistribution)."; \
	  echo "Get them with:  python3 tools/fetch_explorer.py --from DIR   (a folder holding the three files; sha256 checked)"; \
	  echo "           or:  python3 tools/fetch_explorer.py              (regenerate from the live explorer; needs playwright)"; \
	  echo "See paper/data/DATA-SOURCES.md, section 1."; exit 2; fi

$(VENV)/.installed: requirements.txt
	$(PYTHON) -m venv $(VENV)
	$(VENV)/bin/python -m pip install --quiet --upgrade pip
	$(VENV)/bin/python -m pip install --quiet --requirement requirements.txt
	touch $@

venv: $(VENV)/.installed

# The model: every number in paper/results.json, the figures in paper/figures/ and the generated tables paper/*-TABLES.md.
model: explorer venv
	cd paper && $(PY) code/run_all.py

# The site, without the listen player (audio needs local voice servers; see `make audio`). The verifier runs last but one
# and fails the build on any figure that does not match results.json, any untraced number, or any withdrawn claim.
site: venv
	$(PY) site/render_technical.py
	$(PY) site/build_content.py
	$(PY) site/build_site.py
	$(PY) site/build_audio.py --off
	$(PY) site/build_machine.py
	SITE_AUDIO=0 $(PY) site/verify_site_data.py
	$(PY) site/finalize_build.py

verify: venv
	SITE_AUDIO=0 $(PY) site/verify_site_data.py

test: venv
	SITE_AUDIO=0 $(PY) -m unittest discover -s tests -v

# After `make`, the committed results and generated files must be what the code produces.
check-clean:
	git diff --stat --exit-code -- paper/results.json paper/figures paper/*-TABLES.md paper/TECHNICAL.md site/content
	@echo "check-clean: committed results match the code"

# Fetch the source documents (links and hashes in sources/MANIFEST.json) and search every quoted figure again. Network.
# Then `make model` re-reads the fetched texts instead of the last verified record in sources/read_checks.json.
sources: venv
	$(PY) sources/fetch_sources.py

# Optional narration. Needs a Kokoro text-to-speech server at 127.0.0.1:8765, a speech-to-text server at 127.0.0.1:8766
# and ffmpeg. Builds the site with the player and an audio cache in site/audio-cache/ (not committed).
audio: venv
	$(PY) site/render_technical.py
	$(PY) site/build_content.py
	$(PY) site/build_site.py
	$(PY) site/build_audio.py --report
	$(PY) site/build_machine.py
	$(PY) site/verify_site_data.py
	$(PY) site/finalize_build.py

clean:
	rm -rf site/build
