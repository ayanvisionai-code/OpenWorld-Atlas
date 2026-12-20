"""Check that recent editorial URLs are discoverable and internally consistent."""

from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlparse
import json
import re
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
BASE = "https://www.openworldatlas.online"
RECENT = [
    "all-characters-of-gta-6.html",
    "top-gta-6-locations.html",
    "gta-6-leonida-map-regions.html",
    "gta-6-towns-ranked.html",
    "best-setups-for-gta-6.html",
    "best-setup-for-gta-6-on-pc.html",
    "best-setup-for-gta-6-on-xbox.html",
    "best-setup-for-gta-6-on-ps5.html",
    "gta-6-main-missions.html",
    "gta-6-side-missions.html",
    "gta-6-original-score-by-justice.html",
    "blog/gta-6-money-cheat.html",
] + [p.name for p in ROOT.glob("gta-6-side-mission-*.html")]

class Head(HTMLParser):
    def __init__(self):
        super().__init__()
        self.meta = {}
        self.links = {}
        self.images = []
        self.h1 = 0

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "meta" and a.get("name"):
            self.meta[a["name"].lower()] = a.get("content", "")
        if tag == "link" and a.get("rel"):
            self.links[a["rel"].lower()] = a.get("href", "")
        if tag == "img":
            self.images.append(a.get("src", ""))
        if tag == "h1":
            self.h1 += 1

sitemap = {el.text for el in ET.parse(ROOT / "sitemap.xml").findall(".//{*}loc") if el.text}
problems = []
for relative in RECENT:
    file = ROOT / relative
    if not file.is_file():
        problems.append(f"{relative}: missing file")
        continue
    content = file.read_text(encoding="utf-8")
    parser = Head()
    parser.feed(content)
    expected = BASE + "/" + relative.removesuffix(".html").replace("/index", "")
    if parser.links.get("canonical") != expected:
        problems.append(f"{relative}: canonical {parser.links.get('canonical')!r}, expected {expected}")
    if "noindex" in parser.meta.get("robots", "").lower():
        problems.append(f"{relative}: noindex")
    if parser.h1 != 1:
        problems.append(f"{relative}: H1 count {parser.h1}")
    if expected not in sitemap:
        problems.append(f"{relative}: absent from sitemap")
    for src in parser.images:
        if src.startswith("/") and not (ROOT / src.lstrip("/").split("?")[0]).is_file():
            problems.append(f"{relative}: missing local image {src}")
    for data in re.findall(r'<script[^>]+type=["\']application/ld\+json["\'][^>]*>(.*?)</script>', content, re.S | re.I):
        try:
            json.loads(data)
        except json.JSONDecodeError as e:
            problems.append(f"{relative}: invalid JSON-LD: {e}")

for expected_link in ["/gta-6-main-missions", "/gta-6-side-missions"]:
    for file in [ROOT / "index.html", ROOT / "gta-6-side-missions.html"]:
        if expected_link not in file.read_text(encoding="utf-8"):
            problems.append(f"{file.name}: missing {expected_link}")

print(f"Audited {len(RECENT)} recent pages; {len(problems)} issue(s).")
for issue in problems:
    print(issue)
raise SystemExit(bool(problems))
