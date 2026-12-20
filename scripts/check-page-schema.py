"""Check canonical links, JSON-LD syntax, and page/schema consistency."""

from html import unescape
from html.parser import HTMLParser
import json
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
PAGES = [
    "top-gta-6-locations.html", "best-setups-for-gta-6.html",
    "best-setup-for-gta-6-on-pc.html", "best-setup-for-gta-6-on-xbox.html",
    "best-setup-for-gta-6-on-ps5.html", "all-characters-of-gta-6.html",
    "about.html", "blog/index.html", "blog/gta-6-money-cheat.html",
    "blog/gta-6-on-pc.html", "cheats.html", "contact.html",
    "disclaimer.html", "editorial-standards.html", "guides.html",
    "pc.html", "weapons.html",
]


class JSONLD(HTMLParser):
    def __init__(self):
        super().__init__()
        self.collect = False
        self.blocks = []

    def handle_starttag(self, tag, attrs):
        if tag == "script" and dict(attrs).get("type") == "application/ld+json":
            self.collect = True
            self.blocks.append("")

    def handle_data(self, data):
        if self.collect:
            self.blocks[-1] += data

    def handle_endtag(self, tag):
        if tag == "script":
            self.collect = False


for filename in PAGES:
    source = (ROOT / filename).read_text(encoding="utf-8")
    canonical = re.search(r'<link rel="canonical" href="([^"]+)"', source)
    assert canonical, f"Missing canonical: {filename}"
    url = canonical.group(1)
    parser = JSONLD()
    parser.feed(source)
    objects = [json.loads(block) for block in parser.blocks]
    types = [item.get("@type") for item in objects]
    assert len(objects) == len(types) and len(types) == len(set(types)), f"Duplicate types: {filename}"
    assert any(kind in types for kind in ("Article", "AboutPage", "ContactPage", "CollectionPage", "WebPage")), filename
    for item in objects:
        assert item.get("@context") == "https://schema.org", filename
        if item.get("url"):
            assert item["url"] == url, filename
        if item.get("@type") == "BreadcrumbList":
            assert 'class="crumbs"' in source, f"Invisible breadcrumbs: {filename}"
            crumbs = item["itemListElement"]
            assert len(crumbs) >= 2 and [c["position"] for c in crumbs] == list(range(1, len(crumbs) + 1)), filename
            assert crumbs[0]["item"] == "https://www.openworldatlas.online/" and crumbs[-1]["item"] == url, filename
        if item.get("@type") == "Article":
            h1 = re.search(r"<h1(?:\s[^>]*)?>(.*?)</h1>", source, re.I | re.S)
            assert h1, filename
            text = unescape(re.sub(r"<[^>]+>", "", h1.group(1))).strip()
            assert item.get("headline", item.get("name")) == text, f"Headline mismatch: {filename}"
            assert item["mainEntityOfPage"]["@id"] == url, filename
    print(filename, ", ".join(types))

print(f"Validated {len(PAGES)} pages")
