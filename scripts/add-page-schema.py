"""Add truthful JSON-LD to indexable Atlas pages shown in Search Console.

The six new editorial guides already carry Article and BreadcrumbList markup.
Run this script after changing the metadata or breadcrumb trail of a listed page.
"""

from html import unescape
import json
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
SITE = "https://www.openworldatlas.online"
SITE_NAME = "OpenWorld Atlas"
PAGES = {
    "about.html": ("AboutPage", ["Home", "About"]),
    "blog/index.html": ("CollectionPage", None),
    "blog/gta-6-money-cheat.html": ("Article", ["Home", "Blog", "Research status"]),
    "blog/gta-6-on-pc.html": ("Article", ["Home", "Blog", "Platforms"]),
    "cheats.html": ("CollectionPage", ["Home", "Cheat Codes"]),
    "contact.html": ("ContactPage", ["Home", "Contact & Requests"]),
    "disclaimer.html": ("WebPage", None),
    "editorial-standards.html": ("WebPage", ["Home", "Editorial Standards"]),
    "guides.html": ("CollectionPage", ["Home", "Guides"]),
    "pc.html": ("WebPage", ["Home", "Platforms"]),
    "weapons.html": ("CollectionPage", ["Home", "Weapons"]),
}


def meta(source: str, name: str) -> str:
    match = re.search(
        rf'<meta\s+name="{re.escape(name)}"\s+content="([^"]*)"', source, re.I
    )
    if not match:
        raise ValueError(f"Missing {name} meta tag")
    return unescape(match.group(1))


def canonical(source: str) -> str:
    match = re.search(r'<link\s+rel="canonical"\s+href="([^"]+)"', source, re.I)
    if not match or not match.group(1).startswith(SITE + "/"):
        raise ValueError("Missing valid canonical link")
    return match.group(1)


def script(data: dict) -> str:
    payload = json.dumps(data, ensure_ascii=False, separators=(",", ":"))
    return '<script type="application/ld+json">' + payload.replace("<", "\\u003c") + "</script>"


for filename, (page_type, trail) in PAGES.items():
    path = ROOT / filename
    source = path.read_text(encoding="utf-8")
    url = canonical(source)
    description = meta(source, "description")
    title_match = re.search(r"<title>(.*?)</title>", source, re.S | re.I)
    if not title_match:
        raise ValueError(f"Missing title in {filename}")
    title = unescape(title_match.group(1)).strip()
    title = re.sub(r"\s*[|–-]\s*OpenWorld Atlas\s*$", "", title)

    page = {
        "@context": "https://schema.org",
        "@type": page_type,
        "@id": url + "#webpage",
        "url": url,
        "name": title,
        "description": description,
        "isPartOf": {"@type": "WebSite", "@id": SITE + "/#website", "name": SITE_NAME, "url": SITE + "/"},
    }
    if page_type == "Article":
        heading = re.search(r"<h1(?:\s[^>]*)?>(.*?)</h1>", source, re.S | re.I)
        if not heading:
            raise ValueError(f"Missing article H1 in {filename}")
        headline = re.sub(r"<[^>]+>", "", heading.group(1))
        page["headline"] = unescape(headline).strip()
        page["mainEntityOfPage"] = {"@type": "WebPage", "@id": url}
        page["author"] = {"@type": "Organization", "name": SITE_NAME, "url": SITE + "/about"}
        page["publisher"] = {"@type": "Organization", "name": SITE_NAME, "url": SITE + "/"}

    objects = [page]
    if trail is not None:
        if 'class="crumbs"' not in source:
            raise ValueError(f"Schema breadcrumb is not visible in {filename}")
        crumbs = []
        for index, label in enumerate(trail):
            item_url = SITE + "/" if index == 0 else SITE + "/blog" if index == 1 and label == "Blog" else url
            crumbs.append({"@type": "ListItem", "position": index + 1, "name": label, "item": item_url})
        objects.append({"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": crumbs})

    new_markup = "\n".join(script(obj) for obj in objects)
    # The About and Disclaimer pages had basic markup before this script was introduced.
    start = "<!-- atlas-page-schema:start -->"
    end = "<!-- atlas-page-schema:end -->"
    if filename in ("about.html", "disclaimer.html") and start not in source:
        source = re.sub(r'<script type="application/ld\+json">.*?</script>\s*', "", source, flags=re.S)
    block = start + "\n" + new_markup + "\n" + end
    if start in source:
        source = re.sub(re.escape(start) + r".*?" + re.escape(end), lambda _: block, source, flags=re.S)
    else:
        source = source.replace("</head>", block + "\n</head>", 1)
    path.write_text(source, encoding="utf-8")
    print(filename, "->", ", ".join(obj["@type"] for obj in objects))
