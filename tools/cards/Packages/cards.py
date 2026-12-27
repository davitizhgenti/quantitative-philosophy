"""The card commands, for the web. They only mark what each part is; tools/site.py makes the pages. For print, see tools/cards.sty."""
from pathlib import Path
from plasTeX import Command
from plasTeX.PackageResource import PackageTemplateDir

class kind(Command): args = "kind:str"
class standing(Command): args = "standing:str date:str"
class uses(Command): args = "labels:str"
class lean(Command): args = "name:str"
class drawing(Command): args = "idea:str"
class say(Command): args = "self"
class axiom(Command): args = "self"
class follows(Command): args = "self"
class example(Command): args = "self"
class why(Command): args = "self"
class objection(Command): args = "self"
class dropif(Command): args = "self"
class test(Command): args = "number:str verdict:str question what"
class experiment(Command): args = "idea:str file:str name what"

class essay(Command):
    """Reads the idea's essay.tex as if it were written here."""
    args, file = "idea:str", "essay.tex"
    def invoke(self, tex):
        Command.invoke(self, tex)
        tex.input(Path("ideas", self.attributes["idea"], self.file).read_text())
        return []

class tests(essay): file = "tests/tests.tex"

def ProcessOptions(options, document):
    document.addPackageResource(PackageTemplateDir(path=Path(__file__).parent / "templates"))
