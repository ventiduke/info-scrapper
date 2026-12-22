"""The setup guides and skills of each project match their listing, and hold together."""
import json
import re
from html.parser import HTMLParser
from pathlib import Path

import pytest

ROOT = Path(__file__).parent.parent
TOOLKITS = sorted(ROOT.glob("projects/*/toolkit.json"))
ALLOWED = set("h1 h2 h3 p ul ol li pre code strong em a table thead tbody tr th td aside span br main".split())


class Guide(HTMLParser):
    def __init__(self, text):
        super().__init__()
        self.tags, self.links, self.open, self.inside = set(), [], [], False
        self.feed(text)

    def handle_starttag(self, tag, attrs):
        self.inside = self.inside or tag == "main"
        if self.inside:
            self.tags.add(tag)
            if tag != "br":
                self.open.append(tag)
            self.links += [value for name, value in attrs if name == "href"]

    def handle_endtag(self, tag):
        if self.inside:
            assert self.open.pop() == tag, f"</{tag}> closes the wrong element"
            self.inside = bool(self.open)


@pytest.mark.parametrize("path", TOOLKITS, ids=lambda p: p.parent.name)
def test_guides(path):
    listed = [g["id"] for g in json.loads(path.read_text(encoding="utf-8"))["guides"]]
    folder = path.parent / "guides"
    assert sorted(listed) == sorted(f.stem for f in folder.glob("*.html"))
    for name in listed:
        guide = Guide((folder / f"{name}.html").read_text(encoding="utf-8"))
        assert "main" in guide.tags and guide.tags <= ALLOWED, name  # the app drops anything else
        for link in guide.links:
            assert link.startswith("https://") or link.removesuffix(".html") in listed, f"{name}: {link}"


@pytest.mark.parametrize("path", TOOLKITS, ids=lambda p: p.parent.name)
def test_skills(path):
    skills = json.loads(path.read_text(encoding="utf-8"))["skills"]
    folder = path.parent / "skills"
    assert sorted(s["id"] for s in skills) == sorted(f.name for f in folder.iterdir())
    for skill in skills:
        base = folder / skill["id"]
        files = {f.relative_to(base).as_posix() for f in base.rglob("*") if f.is_file() and "__pycache__" not in f.parts}
        assert set(skill["files"]) == files, skill["id"]
        text = (base / "SKILL.md").read_text(encoding="utf-8")
        found = re.match(r"---\nname: ([a-z0-9-]+)\ndescription: (.+)\n---\n", text)
        assert found and found[1] == skill["id"] and len(found[2]) <= 1024
        for used in re.findall(r"\$\{CLAUDE_SKILL_DIR\}/([\w./-]*\w)", text) + re.findall(r"`(references/[\w.-]+)`", text):
            assert (base / used).exists(), f"{skill['id']} mentions {used}"
