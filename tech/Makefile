PY := .venv/bin/python
export PYTHONPATH := .
export PYTHONDONTWRITEBYTECODE := 1
export PATH := $(HOME)/.elan/bin:$(PATH)
LATEX = cd ../ideas && TEXMFVAR=$(CURDIR)/build/texcache TEXINPUTS=../tech/tools:../tech/build: latexmk -lualatex -interaction=nonstopmode -halt-on-error -outdir=../tech/build/pdf
.PHONY: open site watch publish pictures pdf check models structure lean detach

open: site
	@xdg-open build/site/index.html >/dev/null 2>&1 || true

site: pdf
	@$(PY) -m tools.site && echo "the website is ready: tech/build/site/index.html"

watch: site
	@$(PY) -m tools.site --watch

publish:
	@test -z "$$(git status --porcelain)" || { echo "Not published: commit your changes first."; exit 1; }
	@$(MAKE) --no-print-directory site check
	@mkdir -p build/tex && $(PY) -c "from tools.ideas import public; print(public())" > build/tex/public.tex
	@$(LATEX) -g ../tech/build/tex/public.tex > ../tech/build/pdf.log 2>&1 || { grep -A5 '^!' ../tech/build/pdf.log; exit 1; }
	@$(PY) -m tools.site --public
	@sh tools/publish.sh

pictures: $(patsubst models/%/picture.py,picture-%,$(wildcard models/*/picture.py))
picture-%: ; @$(PY) -m models.$*.picture

pdf: pictures
	@mkdir -p build/texcache && $(PY) -m tools.look > build/colours.tex
	@$(LATEX) theory.tex > ../tech/build/pdf.log 2>&1 || { grep -A5 '^!' ../tech/build/pdf.log; exit 1; }

detach: ; @$(PY) -m tools.ideas detach $(IDEA)

check: models structure lean
models: ; $(PY) -m pytest -n 4 -c pyproject.toml --rootdir=.. ../ideas
structure: ; $(PY) -m pytest -n 4 tests
lean:
	@! grep -rnw sorry lean --include=*.lean --exclude-dir=.lake
	@mkdir -p build && cd lean && lake build && cd .. && $(PY) -m tools.ideas lean > build/decls.lean && cd lean && lake env lean ../build/decls.lean
