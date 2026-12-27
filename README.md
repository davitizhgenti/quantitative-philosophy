<!-- Written by `make readme` from the cards. Edit ideas/*/idea.tex instead. -->
# Value and price, in small ideas

A theory of why things have value and how that becomes a price. Each idea fits on one card, adds one thing to the same drawing, and can be removed on its own.

```mermaid
flowchart LR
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
  classDef agreed fill:#cce3fd,color:#191919,stroke:#666
  classDef proposed fill:#fff,stroke-dasharray:4,color:#191919,stroke:#666
  classDef needs_rethinking fill:#ffd9c2,color:#191919,stroke:#666
  classDef rejected fill:#e6e6e6,color:#191919,stroke:#666
```

| | Idea | In one sentence | Kind | Standing |
|---|---|---|---|---|
| 1 | [Ends](ideas/ends/idea.tex) | A valuer has something it values for itself. Here, that is staying alive. | assumption | agreed |
| 2 | [Routes](ideas/routes/idea.tex) | Everything else is valued as a way to get what the end needs, and there are usually several ways. | definition | agreed |
| 3 | [Switch price](ideas/switch_price/idea.tex) | Every route has a price $p^*$ at which you would leave it, or start using it. | derived | agreed |
| 4 | [Theta](ideas/theta/idea.tex) | $\theta = 1 - p/p^*$ says how far you are from switching. | definition | agreed |
| 5 | [Omega](ideas/omega/idea.tex) | The seller has a switch price too. $\omega = 1 - r^*/r$ says how far it is from dropping you. | definition | proposed |
| 6 | [Spread](ideas/spread/idea.tex) | Buyers differ, so a market is a spread of switch prices, not one number. | derived | agreed |
| 7 | [Price](ideas/price/idea.tex) | A price has to fall between what buyers would pay and what sellers would take. Where in between is open. | derived | agreed |
| 8 | [Chains](ideas/chains/idea.tex) | A change passes along a chain until some valuer switches route. | derived | agreed |

## The drawing, one idea at a time

Blue is new. Grey is what you already know.

| | |
|---|---|
| ![Ends](ideas/ends/picture.svg) | ![Routes](ideas/routes/picture.svg) |
| ![Switch price](ideas/switch_price/picture.svg) | ![Theta](ideas/theta/picture.svg) |
| ![Omega](ideas/omega/picture.svg) | ![Spread](ideas/spread/picture.svg) |
| ![Price](ideas/price/picture.svg) | ![Chains](ideas/chains/picture.svg) |

## Use it

```
make web      the theory as web pages, with a clickable map
make show     open those pages on this computer
make pdf      the theory as one PDF
make check    run every check
make detach IDEA=theta    see what would fall without an idea
```

## Attach something to an idea

Put the file in the idea's folder, then add one line to its `idea.tex`:

| Line | What it adds |
|---|---|
| `\drawing{theta}` | the drawing made by `picture.py`, on the web and in the PDF |
| `\widget{theta}` | `widget.html`, such as sliders or an animation; web only |
| `\essay{theta}` | `essay.tex`, a longer text; web and PDF |
