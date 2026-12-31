# Quantitative philosophy

A theory of why things have value and how that becomes a price.

**Read it here: https://davitizhgenti.github.io/quantitative-philosophy/**

Each idea takes one page, with a drawing, sliders to play with, and every test of it, failures too. Any idea can be rejected without losing the rest.

## Writing

Each idea is one folder in `ideas/`. For example, `ideas/existence/` holds:

| | |
|---|---|
| `existence.tex` | the text: **edit this** |
| `experiments/` | anything interesting. Put an HTML page, a picture or a GIF here and it shows up on the idea's page. |
| `tests/` | is it true? `world.tex` lists every test against the world. `test_model.py` checks the model. |

`ideas/theory.tex` is the list of ideas in order. `ideas/decisions.tex` says what was agreed or rejected, and when.

- `make` builds the website and opens it, without a server.
- `make watch` rebuilds it each time you save. Refresh to see the change.
- `make publish` runs every check, then puts the text and the website online. Commit first. Parts marked `% not published` in `theory.tex` stay off the website.

`tech/` holds everything technical. You can ignore it to read or write the theory.

## Licence

Text and drawings: [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Code: MIT. See `LICENSE`.
