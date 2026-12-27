"""The colours in docs/design.md, by name. Pages, drawings and the PDF all take them from here."""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]       # holds ideas/, pages/ and tech/

def tokens(root=ROOT): return dict(re.findall(r'^(\w+): "(#\w+)"$', (root / "tech/docs/design.md").read_text(), re.M))

if __name__ == "__main__":      # for tools/cards.sty
    print("\n".join(f"\\definecolor{{{k}}}{{HTML}}{{{v[1:].upper()}}}" for k, v in tokens().items()))
