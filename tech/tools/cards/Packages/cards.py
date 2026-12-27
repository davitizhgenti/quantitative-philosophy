"""The card commands, for the web. They only mark what each part is; tools/pages.py makes the pages. For print, see tools/cards.sty."""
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

def ProcessOptions(options, document):
    document.addPackageResource(PackageTemplateDir(path=Path(__file__).parent / "templates"))
