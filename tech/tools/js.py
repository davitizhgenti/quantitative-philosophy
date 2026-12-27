"""Asks an experiment's own copy of a formula, so a test can check that it agrees with the Python one."""
import json, re, shutil, subprocess
import pytest

needs_node = pytest.mark.skipif(not shutil.which("node"), reason="needs node")

def ask(page, expression):
    """The value of a JavaScript expression, worked out by the <script id="model"> in an experiment's page."""
    model = re.search(r'<script id="model">(.*?)</script>', page.read_text(), re.S)[1]
    r = subprocess.run(["node", "-e", f"{model}\nconsole.log(JSON.stringify({expression}))"], capture_output=True, text=True, check=True)
    return json.loads(r.stdout)
