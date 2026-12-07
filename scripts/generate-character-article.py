"""Generate a crawlable editorial character roster from the site's reviewed records."""
from html import escape
import json
from pathlib import Path
from urllib.parse import quote

ROOT = Path(__file__).resolve().parents[1]
characters = json.loads((ROOT / "data/characters.json").read_text(encoding="utf-8"))["characters"]
base = "https://www.openworldatlas.online"
slug = "all-characters-of-gta-6"
title = "All Characters of GTA 6"
description = "All characters of GTA 6 in one sourced guide: Jason, Lucia, Mandy and the supporting cast, with illustrated profiles, connections and an editorial IQ discussion."

# Sprite locations are original, illustrated stand-ins; they are not portraits of the game cast.
portrait = {
    "jason-duval": (0, 0), "lucia-caminos": (1, 0), "mandy": (2, 0),
    "brian-heder": (3, 0), "lori-heder": (0, 1), "cal-hampton": (1, 1),
    "boobie-ike": (2, 1), "drequan": (3, 1), "raul-bautista": (0, 2),
    "mia-caminos": (1, 2), "niko-bellic": (2, 2), "donnie": (3, 2),
    "giorgio-gallo": (0, 3), "bae-luxe": (1, 3), "roxy-rashad": (2, 3),
}

def e(value):
    return escape(str(value).replace("\ufffd", "\u2014"), quote=True)

def profile(c):
    col, row = portrait[c["id"]]
    url = "/detail.html?type=character&amp;id=" + quote(c["id"])
    bg = f"background-position:{col * 100 / 3:.3f}% {row * 100 / 3:.3f}%"
    source = next((s for s in c.get("sources", []) if s.startswith("https://www.rockstargames.com/VI")), None)
    if c["id"] == "mandy":
        source = "https://www.rockstargames.com/VI/credits"
    source_link = f'<a href="{e(source)}" target="_blank" rel="noopener noreferrer">Rockstar source</a>' if source else ''
    credit = f'<span>Performer: {e(c["voice"])}</span>' if c.get("voice") else ''
    relations = ", ".join(c.get("relations", []))
    relations_markup = f'<p class="connections"><strong>Connections:</strong> {e(relations)}</p>' if relations else ''
    excerpt = c.get("summary") or c.get("details") or c["role"]
    if len(excerpt) > 150:
        excerpt = excerpt[:150].rsplit(" ", 1)[0] + "..."
    card = f'''<article class="cast-card" id="{e(c['id'])}"><div class="portrait-frame"><div class="portrait" role="img" aria-label="Original conceptual portrait accompanying the {e(c['name'])} profile, not an official character likeness" style="{bg}"></div><span class="portrait-caption">Original illustration</span></div><div class="cast-copy"><span class="cast-type">{e(c['type'])}</span><h3>{e(c['name'])}</h3><p class="cast-role">{e(c['role'])}</p><p class="cast-intro">{e(excerpt)}</p>{relations_markup}<div class="cast-meta">{credit}{source_link}</div><a class="record-link" href="{url}">Read Full Character Details <span aria-hidden="true">&rarr;</span></a></div></article>'''
    return f'<details class="spoiler"><summary>Reveal spoiler profile: {e(c["name"])}</summary>{card}</details>' if c.get("spoiler") else card

main_cast = [c for c in characters if not c.get("spoiler")]
spoilers = [c for c in characters if c.get("spoiler")]
article_schema = {
    "@context": "https://schema.org", "@type": "Article", "headline": title,
    "description": description, "mainEntityOfPage": {"@type": "WebPage", "@id": f"{base}/{slug}"},
    "image": f"{base}/images/editorial/{slug}.webp",
    "author": {"@type": "Organization", "name": "OpenWorld Atlas", "url": f"{base}/about"},
    "publisher": {"@type": "Organization", "name": "OpenWorld Atlas", "url": f"{base}/"},
    "about": {"@type": "VideoGame", "name": "Grand Theft Auto VI"},
}
crumb_schema = {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
    {"@type": "ListItem", "position": 1, "name": "Home", "item": f"{base}/"},
    {"@type": "ListItem", "position": 2, "name": "Characters", "item": f"{base}/characters"},
    {"@type": "ListItem", "position": 3, "name": title, "item": f"{base}/{slug}"},
]}
schema = "\n".join(f'<script type="application/ld+json">{json.dumps(x, ensure_ascii=False).replace("<", "\\u003c")}</script>' for x in (article_schema, crumb_schema))
width, height = 1672, 941
nav = '''<nav class="mast" aria-label="Primary"><div class="mast-inner"><a class="mast-brand" href="/"><img src="/images/openworld-atlas-mark.svg" width="32" height="32" alt="">OpenWorld <strong>Atlas</strong></a><details class="mast-directory"><summary>Browse atlas</summary><div class="atlas-menu"><section><h2>Database</h2><a href="/characters" aria-current="page">Characters</a><a href="/vehicles">Vehicles</a><a href="/map">Locations</a><a href="/missions">Missions</a><a href="/weapons">Weapons</a><a href="/cheats">Cheat codes</a></section><section><h2>Explore</h2><a href="/">Home</a><a href="/guides">Guides</a><a href="/news">News</a><a href="/blog">Journal</a><a href="/setup">Setup planner</a></section><section><h2>Publication</h2><a href="/faq">FAQ</a><a href="/about">About</a><a href="/contact">Contact</a></section></div></details><div class="mast-shortcuts"><a href="/characters">Characters</a><a href="/map">Locations</a><a href="/guides">Guides</a></div><details class="mast-finder"><summary aria-label="Search the Atlas">Search</summary><form action="/search" method="get" role="search"><label for="atlas-nav-query">Search the Atlas</label><div><input id="atlas-nav-query" name="q" type="search" required placeholder="Name, place or cheat code"><button type="submit">Search</button></div></form></details></div></nav>'''

html = f'''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><link rel="icon" href="/favicon.ico"><meta name="theme-color" content="#101018"><title>{title} | OpenWorld Atlas</title><meta name="description" content="{e(description)}"><meta name="robots" content="index, follow, max-snippet:-1, max-image-preview:large"><link rel="canonical" href="{base}/{slug}"><meta property="og:type" content="article"><meta property="og:title" content="{title} | OpenWorld Atlas"><meta property="og:description" content="{e(description)}"><meta property="og:url" content="{base}/{slug}"><meta property="og:image" content="{base}/images/editorial/{slug}.webp"><meta name="twitter:card" content="summary_large_image"><link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin><link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&amp;family=Space+Grotesk:wght@500;600;700&amp;display=swap" rel="stylesheet"><link rel="stylesheet" href="/styles.css?v=7"><link rel="stylesheet" href="/atlas.css?v=2">{schema}<script defer src="/js/masthead.js"></script>
<style>
.cast-story{{max-width:1100px;padding-bottom:84px}}.cast-story .crumbs{{margin:26px 0}}.cast-story .page-head{{max-width:810px}}.cast-story .intro{{font-size:1.12rem;max-width:72ch;color:var(--ink)}}.cast-hero-figure{{margin:28px 0 36px}}.cast-hero-figure img{{display:block;width:100%;height:auto;max-height:480px;aspect-ratio:16/9;object-fit:cover;border-radius:16px;border:1px solid var(--border)}}.cast-hero-figure figcaption{{color:var(--muted);font-size:.84rem;margin-top:9px}}.story-copy{{max-width:790px;line-height:1.8}}.story-copy h2,.cast-section h2{{font-size:clamp(1.5rem,3vw,2.1rem);margin:28px 0 10px}}.story-copy p{{margin:0 0 15px}}.story-copy .note{{padding:18px 20px;border-left:3px solid var(--accent);background:var(--bg-2);border-radius:0 10px 10px 0}}.jump{{display:flex;flex-wrap:wrap;gap:10px;margin:28px 0}}.jump a{{border:1px solid var(--border);padding:8px 14px;border-radius:999px;color:var(--ink)}}.cast-section{{margin-top:42px}}.cast-section>.section-deck{{color:var(--muted);margin:0 0 22px}}.cast-grid{{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));align-items:start;gap:20px}}
.cast-card{{display:grid;grid-template-columns:150px minmax(0,1fr);overflow:hidden;background:var(--card);border:1px solid var(--border);border-radius:15px;box-shadow:0 8px 24px rgba(0,0,0,.13)}}
.portrait-frame{{min-width:0;background:#171923;border-right:1px solid var(--border);padding:10px;display:flex;flex-direction:column;gap:10px}}
.portrait{{width:100%;aspect-ratio:1/1;border-radius:9px;background-image:url('/images/editorial/all-characters-of-gta-6-portraits.webp?v=3');background-size:400% 400%;background-repeat:no-repeat;background-color:var(--bg-2);border:1px solid #434855}}
.portrait-caption{{font-size:.67rem;line-height:1.4;letter-spacing:.04em;color:var(--muted);text-align:center}}
.cast-copy{{padding:19px;min-width:0;display:flex;flex-direction:column;align-items:flex-start}}
.cast-type{{text-transform:uppercase;letter-spacing:.12em;color:var(--teal);font-size:.73rem;font-weight:700}}
.cast-copy h3{{margin:3px 0 5px;font-size:1.23rem;line-height:1.3}}
.cast-copy p{{color:var(--muted);font-size:.88rem;line-height:1.55;margin:6px 0}}
.cast-copy .cast-role{{color:var(--ink);font-weight:600}}
.cast-copy .cast-intro{{max-width:47ch}}
.cast-copy .connections{{border-top:1px solid var(--border);padding-top:10px;width:100%;font-size:.8rem}}
.cast-meta{{display:flex;flex-wrap:wrap;gap:5px 14px;font-size:.78rem;margin:8px 0 12px}}
.cast-meta span{{color:var(--muted)}}
.record-link{{display:inline-flex;align-items:center;justify-content:center;gap:8px;border:1px solid rgba(255,161,183,.65);border-radius:9px;padding:9px 12px;font-size:.84rem;font-weight:700;color:var(--ink);background:rgba(255,161,183,.08);line-height:1.3;margin-top:auto;text-align:center}}
.record-link:hover{{background:rgba(255,161,183,.17);text-decoration:none}}
.spoiler{{margin:16px 0;border:1px solid var(--border);background:var(--bg-2);border-radius:12px;padding:0}}
.spoiler>summary{{padding:12px 18px}}
.spoiler .cast-card{{margin:0 12px 12px}}
.iq-panel{{border:1px solid var(--border);background:linear-gradient(130deg,#201e2c,#191824);padding:23px;border-radius:16px;margin-top:37px}}
.iq-panel ol{{padding-left:22px}}.iq-panel li{{margin:10px 0}}
.sources{{margin-top:42px;border-top:1px solid var(--border);padding-top:18px}}.sources ul{{padding-left:20px}}.sources li{{margin:7px 0}}.closing-cta{{margin:36px 0}}
@media(max-width:900px){{.cast-grid{{grid-template-columns:1fr}}.cast-card{{grid-template-columns:158px minmax(0,1fr)}}}}
@media(max-width:560px){{.cast-story{{padding-left:16px;padding-right:16px}}.cast-grid{{gap:14px}}.cast-card{{grid-template-columns:112px minmax(0,1fr)}}.portrait-frame{{padding:7px;gap:8px}}.portrait-caption{{font-size:.59rem}}.cast-copy{{padding:13px}}.cast-copy h3{{font-size:1.08rem}}.cast-copy p{{font-size:.81rem;line-height:1.48}}.cast-copy .connections{{font-size:.75rem}}.cast-meta{{font-size:.73rem}}.record-link{{width:100%;font-size:.76rem;padding:9px 7px}}}}
@media(max-width:370px){{.cast-card{{grid-template-columns:94px minmax(0,1fr)}}.portrait-frame{{padding:5px}}.cast-copy{{padding:10px}}.record-link{{font-size:.72rem}}}}
</style></head><body><a class="skip" href="#main">Skip to content</a>{nav}<main class="wrap cast-story" id="main"><nav class="crumbs" aria-label="Breadcrumb"><a href="/">Home</a> &gt; <a href="/characters">Characters</a> &gt; <span aria-current="page">{title}</span></nav>
<header class="page-head"><span class="updated">OpenWorld Atlas / character field guide</span><h1>{title}</h1><p class="intro">All characters of GTA 6 covered in this guide include Jason Duval, Lucia Caminos, Mandy and the named supporting cast in our Atlas records. Browse {len(characters)} sourced profiles, their connections and an optional editorial look at who plans furthest ahead.</p></header>
<figure class="cast-hero-figure"><img src="/images/editorial/{slug}.webp" width="{width}" height="{height}" alt="Original editorial illustration of a fictional coastal crime-drama ensemble at sunset" fetchpriority="high"><figcaption>Original conceptual art for OpenWorld Atlas. The figures and portraits below are illustrative stand-ins, not official Rockstar artwork or exact character likenesses.</figcaption></figure>
<article class="story-copy"><h2>Who is in the GTA 6 cast?</h2><p>The story begins with two playable leads: Jason Duval, whose work for Keys drug runners pulls him deeper into trouble, and Lucia Caminos, newly out of prison and determined to build a better life. Their partnership connects the coastal underworld with Vice City's clubs, studios and bigger scores. The all characters of GTA 6 list below follows those connections rather than reducing everyone to a name and a face.</p><p>Brian Heder gives Jason a place to stay in exchange for work; Brian's wife Lori and Jason's friend Cal Hampton belong to that Keys circle. In Vice City, Boobie Ike backs Only Raw Records with Dre'Quan Priest. The label signs Bae-Luxe and Roxy, the duo known as Real Dimez. Raul Bautista brings a bank robber's appetite for risk. These roles and relationships come from Rockstar's published character profiles and credits.</p><h2>Where does Mandy fit?</h2><p>Mandy is one of Brian's tenants and appears in Jason's early Pipework mission. She became a much-discussed character after release, although she is not a playable lead. Rockstar's credits name Lexie Shoaibi as her performer. Our profile keeps the mission details separate from fan theories: a suggestive scene is not proof of an unannounced storyline.</p><h2>What does “all” include here?</h2><p>This page covers every named profile currently reviewed in the <a href="/characters">Atlas character database</a>, including Lucia's mother Mia, Donnie and optional late-story profiles hidden below a spoiler control. It is a maintained guide, not a claim to list every pedestrian or every credit in the game. Each card links to a fuller record, and the Rockstar sources at the end distinguish published facts from our editorial interpretation.</p><p class="note"><strong>About IQ rankings:</strong> A social post ranks characters by “IQ,” but Rockstar has not published IQ scores for this cast. We discuss strategic behavior as an opinion based on described actions, without invented numbers or pretending that intelligence can be measured from a short biography.</p></article>
<nav class="jump" aria-label="On this page"><a href="#roster">Character profiles</a><a href="#iq-discussion">Editorial IQ discussion</a><a href="#spoilers">Spoiler profiles</a><a href="#sources">Sources</a></nav>
<section class="cast-section" id="roster"><h2>The character roster</h2><p class="section-deck">{len(main_cast)} visible profiles, plus {len(spoilers)} spoiler profiles. These original portraits use loose visual cues only; no image represents an actual game model.</p><div class="cast-grid">{''.join(profile(c) for c in main_cast)}</div></section>
<section class="iq-panel" id="iq-discussion"><h2>Who seems most strategically minded?</h2><p>This is our editorial reading of choices and schemes, <strong>not an IQ test or an official ranking</strong>. The <a href="https://x.com/adityawrte/status/2126687701353300185" target="_blank" rel="noopener noreferrer">social post that sparked the question</a> does not supply a verifiable in-game IQ statistic.</p><ol><li><strong>Lucia Caminos:</strong> Rockstar describes someone determined to make smarter moves after prison.</li><li><strong>Boobie Ike:</strong> He turned street money into several businesses and a record label partnership.</li><li><strong>Raul Bautista:</strong> He is experienced and adaptable, though Rockstar also calls his approach reckless.</li><li><strong>Dre'Quan Priest:</strong> He recognizes that a signed act and a hit record can open doors beyond his earlier work.</li><li><strong>Cal Hampton:</strong> Information gathering is his strength, even when paranoia gets in the way.</li></ol><p>Jason, Brian and the rest do not need a fictional score to be interesting. Their different priorities make the cast work.</p></section>
<section class="cast-section" id="spoilers"><h2>Late-story profiles</h2><p class="section-deck">Open a profile only if you are comfortable with character and mission spoilers.</p>{''.join(profile(c) for c in spoilers)}</section>
<p class="closing-cta"><a class="btn" href="/characters">Browse the full GTA 6 character database &rarr;</a></p><p>Continue exploring the <a href="/">OpenWorld Atlas homepage</a> or read our <a href="/editorial-standards">editorial standards</a>.</p>
<section class="sources" id="sources"><h2>Sources and corrections</h2><ul><li><a href="https://www.rockstargames.com/VI" target="_blank" rel="noopener noreferrer">Rockstar Games: GTA VI character biographies</a></li><li><a href="https://www.rockstargames.com/VI/credits" target="_blank" rel="noopener noreferrer">Rockstar Games: official cast credits, including Mandy and Real Dimez</a></li><li><a href="/characters">OpenWorld Atlas: sourced character records</a></li></ul><p>Found an error or an updated credit? <a href="/contact">Send a correction</a>. Fan theories and the editorial strategy order are not presented as official facts.</p></section>
</main><footer><div class="footer-inner"><div><a class="logo" href="/">OPENWORLD ATLAS</a><p class="disclaimer">Independent, unofficial GTA VI editorial guide. Not affiliated with Rockstar Games or Take-Two Interactive. Illustrations are conceptual, not official game imagery.</p></div><div class="fnav"><a href="/characters">Characters</a><a href="/guides">Guides</a><a href="/about">About</a><a href="/contact">Contact</a><a href="/disclaimer">Legal</a></div></div></footer></body></html>'''
(ROOT / f"{slug}.html").write_text(html, encoding="utf-8")
print(f"Generated {slug}.html with {len(characters)} profiles")
