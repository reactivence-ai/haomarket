"""Restore original HTML from Chromium's saved view-source pages."""
from html.parser import HTMLParser
from pathlib import Path
import re


ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "restored"


class SourceParser(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.in_line = False
        self.depth = 0
        self.parts = []
        self.lines = []

    def handle_starttag(self, tag, attrs):
        classes = dict(attrs).get("class", "").split()
        if tag == "td" and "line-content" in classes:
            self.in_line = True
            self.depth = 1
            self.parts = []
        elif self.in_line:
            self.depth += 1

    def handle_startendtag(self, tag, attrs):
        pass

    def handle_endtag(self, tag):
        if not self.in_line:
            return
        self.depth -= 1
        if tag == "td" and self.depth == 0:
            self.lines.append("".join(self.parts))
            self.in_line = False

    def handle_data(self, data):
        if self.in_line:
            self.parts.append(data)


def slug(path: Path) -> str:
    name = path.stem
    name = re.sub(r"^(view-source_https___)?haomarket\.uz_?", "", name)
    return re.sub(r"[^a-zA-Z0-9_-]+", "-", name).strip("-") or "home"


OUT.mkdir(exist_ok=True)
files = [p for p in ROOT.glob("*.html") if p.name != "index.html"]
for source in files:
    parser = SourceParser()
    parser.feed(source.read_text(encoding="utf-8"))
    if not parser.lines:
        continue
    target = OUT / f"{slug(source)}.html"
    target.write_text("\n".join(parser.lines), encoding="utf-8")
    print(f"{source.name} -> {target.relative_to(ROOT)} ({len(parser.lines)} lines)")
