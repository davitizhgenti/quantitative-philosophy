PY := .venv/bin/python
FOLDERS := $(shell $(PY) -m tools.ideas folders)
export PYTHONPATH := .
export PATH := $(HOME)/.elan/bin:$(PATH)
.PHONY: pictures web show pdf readme check models structure lean detach

pictures: $(FOLDERS:%=picture-%)
picture-%: ; @$(PY) -m ideas.$*.picture

web: pictures
	@$(PY) -m tools.site build/web && echo "build/web is ready"

show: web
	@echo "open http://localhost:8642"; cd build/web && python3 -m http.server --bind 127.0.0.1 8642

pdf: pictures
	@mkdir -p build && $(PY) -m tools.look > build/colours.tex
	@TEXINPUTS=tools:build: latexmk -lualatex -interaction=nonstopmode -halt-on-error -outdir=build/pdf theory.tex

readme: ; @$(PY) -m tools.ideas readme
detach: ; @$(PY) -m tools.ideas detach $(IDEA)

check: models structure lean
models: ; $(PY) -m pytest -n 4 ideas
structure: ; $(PY) -m pytest -n 4 tests
lean:
	@! grep -rnw sorry lean --include=*.lean --exclude-dir=.lake
	@cd lean && lake build && cd .. && $(PY) -m tools.ideas lean > build/decls.lean && cd lean && lake env lean ../build/decls.lean
