"""Web version of the card commands. The print version is tools/cards.sty.
It uses plastexdepgraph for the clickable map and colours each idea by where it stands."""
from pathlib import Path
from plasTeX import Command
from plasTeX.PackageResource import PackageTemplateDir
from tools.ideas import COLOURS, load, standings

HERE = Path(__file__).parent

class kind(Command): args = "kind:str"
class standing(Command):
    args = "standing:str date:str"
    @property
    def now(self):
        """Where the idea stands now, which can differ from what the card says if something below it was rejected."""
        node, known = self.parentNode, self.ownerDocument.userdata["standings"]
        while node.id not in known: node = node.parentNode
        return known[node.id]
class lean(Command): args = "name:str"
class drawing(Command): args = "idea:str"
class widget(Command): args = "idea:str"
class maplink(Command): pass
class essay(Command):
    args = "idea:str"
    def invoke(self, tex):
        """Read the idea's essay.tex as if it were written here."""
        Command.invoke(self, tex)
        tex.input(Path(f"ideas/{self.attributes['idea']}/essay.tex").read_text())
        return []
class say(Command): args = "self"
class example(Command): args = "self"
class why(Command): args = "self"
class objection(Command): args = "self"
class dropif(Command): args = "self"

def ProcessOptions(options, document):
    plugins = document.config["general"].data["plugins"].value
    if "plastexdepgraph" not in plugins:
        plugins.append("plastexdepgraph")
    document.context.loadPythonPackage(document, "depgraph", {"thms": "idea", "title": "How the ideas rest on each other"})
    document.addPackageResource([PackageTemplateDir(path=HERE / "templates")])
    now = standings(load())
    graph = document.userdata["dep_graph"]
    graph["fillcolorizer"] = lambda node: COLOURS[now[node.id]]
    graph["colorizer"] = lambda node: "#666666"
    graph["stylerizer"] = lambda node: "filled,rounded"
    graph["shapes"] = {"idea": "box"}
    graph["legend"] = [(f'<span class="dot" style="background:{c}"></span>', s) for s, c in COLOURS.items()]
    document.userdata["standings"] = now
