from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlparse
from collections import Counter

ROOT = Path(__file__).resolve().parent.parent

class Links(HTMLParser):
    def __init__(self):
        super().__init__()
        self.urls = []
    def handle_starttag(self, tag, attrs):
        data = dict(attrs)
        for key in ("href", "action", "src", "formaction"):
            if key in data:
                self.urls.append((tag, key, data[key]))

rows = []
for file in sorted((ROOT / "restored").glob("*.html")):
    parser = Links(); parser.feed(file.read_text(encoding="utf-8"))
    for tag, attr, url in parser.urls:
        parsed = urlparse(url)
        if parsed.netloc == "haomarket.uz" or url.startswith("/"):
            rows.append((file.name, tag, attr, parsed.path or url))

counts = Counter(path for _, _, _, path in rows)
for path, count in sorted(counts.items()):
    print(f"{count:3}  {path}")
print(f"\nPages: {len(list((ROOT / 'restored').glob('*.html')))}, internal references: {len(rows)}, unique routes: {len(counts)}")
