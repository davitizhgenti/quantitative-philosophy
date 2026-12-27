PY := .venv/bin/python
FOLDERS := $(shell $(PY) -m tools.ideas folders)
export PYTHONPATH := .
export PATH := $(HOME)/.elan/bin:$(PATH)
.PHONY: pictures web show pdf readme check models structure lean detach

pictures: $(FOLDERS:%=picture-%)
picture-%: ; @$(PY) -m ideas.$*.picture

web: pictures
	@rm -rf build/web
	@.venv/bin/plastex -c plastex.cfg theory.tex > build/web.log 2>&1
	@! grep -E 'ERROR|File not found|Traceback|could not be resolved' build/web.log
	@for f in $(FOLDERS); do mkdir -p build/web/ideas/$$f; cp ideas/$$f/picture.svg build/web/ideas/$$f/; [ ! -f ideas/$$f/widget.html ] || cp ideas/$$f/widget.html build/web/ideas/$$f/; done
	@test -f build/web/dep_graph_document.html && echo "build/web is ready"

show: web
	@echo "open http://localhost:8000"; cd build/web && python3 -m http.server --bind 127.0.0.1 8000

pdf: pictures
	@TEXINPUTS=tools: latexmk -lualatex -interaction=nonstopmode -halt-on-error -outdir=build/pdf theory.tex

readme: ; @$(PY) -m tools.ideas readme
detach: ; @$(PY) -m tools.ideas detach $(IDEA)

check: models structure lean
models: ; $(PY) -m pytest -n 4 ideas
structure: ; $(PY) -m pytest -n 4 tests
lean:
	@! grep -rnw sorry lean --include=*.lean --exclude-dir=.lake
	@cd lean && lake build && cd .. && $(PY) -m tools.ideas lean > build/decls.lean && cd lean && lake env lean ../build/decls.lean
