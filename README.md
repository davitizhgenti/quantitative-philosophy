<!-- Written by `make readme` from the cards. Edit ideas/*/idea.tex instead. -->
# Value and price, in small ideas

A theory of why things have value and how that becomes a price. Each idea has one page, adds one thing to a shared drawing, and can be removed on its own.

```mermaid
flowchart LR
  i_existence["Existence"]:::proposed
  i_ends["Ends"]:::agreed
  i_routes["Routes"]:::agreed
  i_switch_price["Switch price"]:::agreed
  i_theta["Theta"]:::agreed
  i_omega["Omega"]:::proposed
  i_spread["Spread"]:::agreed
  i_price["Price"]:::agreed
  i_chains["Chains"]:::agreed
  i_ends --> i_routes
  i_routes --> i_switch_price
  i_switch_price --> i_theta
  i_switch_price --> i_omega
  i_theta --> i_spread
  i_omega --> i_price
  i_spread --> i_price
  i_switch_price --> i_chains
  classDef agreed fill:#ffffff,color:#16191a,stroke:#16191a
  classDef proposed fill:#ffffff,color:#16191a,stroke:#16191a,stroke-dasharray:4
  classDef needs_rethinking fill:#ffffff,color:#16191a,stroke:#a03c00,stroke-width:3px
  classDef rejected fill:#ffffff,color:#16191a,stroke:#c6cccd
```

## Ground

| | Idea | In one sentence | Standing | Tests against the world |
|---|---|---|---|---|
| 1 | [Existence](ideas/existence/idea.tex) | Everything there is belongs to one whole. A thing is in it or it isn't, never partly. | proposed | none yet |

## Value

| | Idea | In one sentence | Standing | Tests against the world |
|---|---|---|---|---|
| 2 | [Ends](ideas/ends/idea.tex) | A valuer has something it values for itself. Here, that is staying alive. | agreed | none yet |
| 3 | [Routes](ideas/routes/idea.tex) | Everything else is valued as a way to get what the end needs, and there are usually several ways. | agreed | 0 of 5 passed |
| 4 | [Switch price](ideas/switch_price/idea.tex) | Every route has a price $p^*$ at which you would leave it, or start using it. | agreed | 0 of 2 passed |
| 5 | [Theta](ideas/theta/idea.tex) | $\theta = 1 - p/p^*$ says how far you are from switching. | agreed | 0 of 2 passed |
| 6 | [Omega](ideas/omega/idea.tex) | The seller has a switch price too. $\omega = 1 - r^*/r$ says how far it is from dropping you. | proposed | 0 of 3 passed |

## Markets

| | Idea | In one sentence | Standing | Tests against the world |
|---|---|---|---|---|
| 7 | [Spread](ideas/spread/idea.tex) | Buyers differ, so a market is a spread of switch prices, not one number. | agreed | 0 of 5 passed |
| 8 | [Price](ideas/price/idea.tex) | A price has to fall between what buyers would pay and what sellers would take. Where in between is open. | agreed | 0 of 5 passed |
| 9 | [Chains](ideas/chains/idea.tex) | A change passes along a chain until some valuer switches route. | agreed | 0 of 4 passed |

## The drawing, one idea at a time

Petrol is new. Grey is what you already know.

| | |
|---|---|
| ![Existence](ideas/existence/picture.svg) | ![Ends](ideas/ends/picture.svg) |
| ![Routes](ideas/routes/picture.svg) | ![Switch price](ideas/switch_price/picture.svg) |
| ![Theta](ideas/theta/picture.svg) | ![Omega](ideas/omega/picture.svg) |
| ![Spread](ideas/spread/picture.svg) | ![Price](ideas/price/picture.svg) |
| ![Chains](ideas/chains/picture.svg) |

## Use it

```
make web      the theory as web pages, with a clickable map
make show     open those pages on this computer
make pdf      the theory as one PDF
make check    run every check
make detach IDEA=theta    see what would fall without an idea
```

## What is in an idea's folder

| | |
|---|---|
| `idea.tex` | the idea itself: one sentence, an example, why believe it, the best objection, when to drop it |
| `model.py`, `picture.py` | the idea as code, and its drawing |
| `tests/` | is it true? `test_model.py` checks the model; `tests.tex` lists every test against the world, failures too |
| `experiments/` | anything interesting: sliders, simulations, animations, pictures |

Test numbers follow the private lab notebook they come from. Tests of ideas that are not here yet are left out.

## Attach something to an idea

Put the file in the idea's folder, then add one line to its `idea.tex`:

| Line | What it adds |
|---|---|
| `\drawing{theta}` | the drawing made by `picture.py`, on the web and in the PDF |
| `\experiment{theta}{sliders.html}{Name}{What it shows}` | a file in `experiments/`: a page with sliders, or a picture or GIF; web only |
| `\tests{theta}` | the rows of `tests/tests.tex` |
| `\essay{theta}` | `essay.tex`, a longer text; web and PDF |
