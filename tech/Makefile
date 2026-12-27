PY := .venv/bin/python
export PYTHONPATH := .
export PYTHONDONTWRITEBYTECODE := 1
export PATH := $(HOME)/.elan/bin:$(PATH)
.PHONY: page watch pictures pdf check models structure lean detach

page: pictures
	@$(PY) -m tools.page && echo "open index.html"

watch: page
	@$(PY) -m tools.page --watch

pictures: $(patsubst models/%/picture.py,picture-%,$(wildcard models/*/picture.py))
picture-%: ; @$(PY) -m models.$*.picture

pdf: pictures
	@mkdir -p build/texcache && $(PY) -m tools.look > build/colours.tex
	@cd ../ideas && TEXMFVAR=$(CURDIR)/build/texcache TEXINPUTS=../tech/tools:../tech/build: latexmk -lualatex -interaction=nonstopmode -halt-on-error -outdir=../tech/build/pdf theory.tex
	@cp build/pdf/theory.pdf ../

detach: ; @$(PY) -m tools.ideas detach $(IDEA)

check: models structure lean
models: ; $(PY) -m pytest -n 4 -c pyproject.toml --rootdir=.. ../ideas
structure: ; $(PY) -m pytest -n 4 tests
lean:
	@! grep -rnw sorry lean --include=*.lean --exclude-dir=.lake
	@mkdir -p build && cd lean && lake build && cd .. && $(PY) -m tools.ideas lean > build/decls.lean && cd lean && lake env lean ../build/decls.lean
