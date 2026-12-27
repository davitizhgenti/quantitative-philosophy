PY := .venv/bin/python
export PYTHONPATH := .
export PATH := $(HOME)/.elan/bin:$(PATH)
.PHONY: pages pictures pdf check models structure lean detach

pages: pictures
	@$(PY) -m tools.pages && echo "open pages/index.html"

pictures: $(patsubst models/%/picture.py,picture-%,$(wildcard models/*/picture.py))
picture-%: ; @$(PY) -m models.$*.picture

pdf: pictures
	@mkdir -p ../pages && $(PY) -m tools.look > build/colours.tex
	@cd ../ideas && TEXMFVAR=$(CURDIR)/build/texcache TEXINPUTS=../tech/tools:../tech/build: latexmk -lualatex -interaction=nonstopmode -halt-on-error -outdir=../tech/build/pdf theory.tex
	@cp build/pdf/theory.pdf ../pages/

detach: ; @$(PY) -m tools.ideas detach $(IDEA)

check: models structure lean
models: ; $(PY) -m pytest -n 4 models
structure: ; $(PY) -m pytest -n 4 tests
lean:
	@! grep -rnw sorry lean --include=*.lean --exclude-dir=.lake
	@mkdir -p build && cd lean && lake build && cd .. && $(PY) -m tools.ideas lean > build/decls.lean && cd lean && lake env lean ../build/decls.lean
