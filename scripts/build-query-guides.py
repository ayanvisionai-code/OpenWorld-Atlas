"""Build two original, source-led guides for distinct Search Console queries."""
from pathlib import Path
import html
import json

root = Path(__file__).resolve().parents[1]
base = 'https://www.openworldatlas.online'
official = 'https://www.rockstargames.com/VI/only-in-leonida/ambrosia'

pages = [
    dict(slug='gta-6-leonida-map-regions', title='GTA 6 Leonida Map Regions', image='gta-6-leonida-map-regions.webp',
         description='Explore six GTA 6 Leonida map regions named by Rockstar, from Vice City and the Keys to Grassrivers and Mount Kalaga.',
         eyebrow='Field guide / Leonida', intro='Rockstar presents six named areas for exploring Leonida: Vice City, the Leonida Keys, Port Gellhorn, Ambrosia, Grassrivers, and Mount Kalaga National Park. This guide explains the character of each place and how to use the atlas when choosing where to explore.',
         sections=[
          ('Vice City and the Leonida Keys','Vice City is the urban anchor: a coastal city of beaches, nightlife and dense streets. The Leonida Keys change the pace with islands, bridges and waterfront routes. If you want a city-to-coast trip, these two areas are a natural pair. Our location directory lets you look up individual places as you travel.'),
          ('Port Gellhorn and Ambrosia','Port Gellhorn is a distinct coastal area in Rockstar’s regional presentation; Ambrosia takes the guide inland. These are useful contrasts for players who want more than the familiar Vice City skyline. Rockstar names them as areas, but its promotional page is not a street-by-street map: check the in-game map for an exact starting point or road.'),
          ('Grassrivers and Mount Kalaga','Grassrivers is the wetlands part of the journey, while Mount Kalaga National Park supplies the northern wilderness. They are good choices for players interested in different terrain and a slower route away from the city. Do not assume that every landmark shown in promotional art is a marked objective or fast-travel point.'),
          ('How to read the regional list','The six names above come from Rockstar’s Leonida presentation. They describe broad areas, not every town, neighborhood or named stop in the finished game. For a searchable breakdown of individual destinations, open the atlas location directory. For an editorial shortlist of places to see first, read Top GTA 6 Locations.')],
         image_alt='Original editorial illustration of a fictional coast, islands, wetlands and hills at dusk'),
    dict(slug='gta-6-towns-ranked', title='GTA 6 Towns Ranked', image='gta-6-towns-ranked.png',
         description='An editorial ranking of GTA 6 urban destinations: Vice City, Port Gellhorn and Ambrosia, with clear source notes and reasons for each pick.',
         eyebrow='Editorial ranking / Places', intro='Which GTA 6 town is most interesting to visit? Our three picks put Vice City first for variety, Port Gellhorn second for a different coastal feel, and Ambrosia third for an inland change of scene. This is an editorial route, not an official Rockstar ranking or a list of every town.',
         sections=[
          ('1. Vice City - best all-round starting point','The most recognizable urban destination is also the easiest recommendation if you have limited time. Rockstar places Vice City at the center of its Leonida introduction. Its waterfront, dense city blocks and access to the surrounding coast give you the widest contrast in a single outing. Start here if your priority is seeing the game’s urban identity.'),
          ('2. Port Gellhorn — best coastal alternative','Port Gellhorn earns second place because it moves the journey beyond Vice City without losing the coastal setting. Rockstar gives it a separate regional identity. It is a useful destination when you want a different backdrop or a road trip. Use the in-game map for individual stops; we are not claiming a particular mission, store or reward at a specific street corner.'),
          ('3. Ambrosia - best inland contrast','Ambrosia belongs on this short list because it takes the trip away from the obvious beach and skyline imagery. Rockstar features it as one of Leonida’s named areas. We rank it third as a change of pace, not because the game assigns it a score. How much time you spend there will depend on the activities you enjoy.'),
          ('What about the Keys and the wilderness?','The Leonida Keys, Grassrivers and Mount Kalaga National Park are major places to explore, but they are islands, wetlands and parkland rather than entries in this urban shortlist. For all six of Rockstar’s named areas, read our Leonida map regions guide. For individual stops and a broader destination list, browse the atlas locations page.')],
         image_alt='Original editorial coastal road illustration with warm sunset light'),
]

for entry in pages:
    slug, title = entry['slug'], entry['title']
    url = f'{base}/{slug}'
    image = f'{base}/images/editorial/{entry["image"]}'
    article = {'@context':'https://schema.org','@type':'Article','@id':url+'#article','headline':title,'description':entry['description'],'url':url,'image':image,'dateModified':'2026-12-15','author':{'@type':'Organization','name':'OpenWorld Atlas','url':base+'/'},'publisher':{'@type':'Organization','name':'OpenWorld Atlas','url':base+'/'}}
    crumbs = {'@context':'https://schema.org','@type':'BreadcrumbList','itemListElement':[{'@type':'ListItem','position':1,'name':'Home','item':base+'/'},{'@type':'ListItem','position':2,'name':'Locations','item':base+'/map'},{'@type':'ListItem','position':3,'name':title,'item':url}]}
    sections = ''.join(f'<section><h2>{html.escape(head)}</h2><p>{html.escape(body)}</p></section>' for head,body in entry['sections'])
    body = f'''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{title} | OpenWorld Atlas</title><meta name="description" content="{html.escape(entry['description'],quote=True)}"><meta name="robots" content="index,follow,max-image-preview:large"><link rel="canonical" href="{url}">
<meta property="og:title" content="{title} | OpenWorld Atlas"><meta property="og:description" content="{html.escape(entry['description'],quote=True)}"><meta property="og:image" content="{image}"><meta property="og:url" content="{url}">
<link rel="stylesheet" href="/styles.css?v=7"><link rel="stylesheet" href="/atlas.css?v=2"><link rel="stylesheet" href="/mission-update.css?v=4"><script defer src="/js/masthead.js"></script>
<script type="application/ld+json">{json.dumps(article,ensure_ascii=False)}</script><script type="application/ld+json">{json.dumps(crumbs,ensure_ascii=False)}</script>
<style>.query-guide{{max-width:1100px;margin:auto;padding:clamp(22px,5vw,64px) 22px 90px}}.query-guide .crumbs{{margin-bottom:28px}}.query-guide h1{{max-width:18ch;font-size:clamp(2.5rem,6vw,5rem);line-height:1.05}}.query-guide .lead{{max-width:75ch;font-size:1.15rem;line-height:1.7}}.query-guide figure{{margin:32px 0}}.query-guide img{{display:block;width:100%;max-height:510px;object-fit:cover;border-radius:22px}}.query-guide figcaption{{font-size:.85rem;margin-top:10px;opacity:.8}}.query-grid{{display:grid;grid-template-columns:minmax(0,1fr) 260px;gap:40px}}.query-grid section{{margin:0 0 28px}}.query-grid section p{{line-height:1.75}}.query-aside{{align-self:start;padding:22px;border:1px solid #ffffff34;border-radius:18px;background:#191728}}.query-aside a{{display:block;margin:13px 0;color:#ff9caa}}@media(max-width:760px){{.query-grid{{grid-template-columns:1fr}}.query-guide img{{max-height:320px}}}}</style></head>
<body><a class="skip" href="#main">Skip to content</a><nav class="mast" aria-label="Primary"><div class="mast-inner"><a class="mast-brand" href="/"><img src="/images/openworld-atlas-mark.svg" width="32" height="32" alt="">OpenWorld <strong>Atlas</strong></a><details class="mast-directory"><summary>Browse atlas</summary><div class="atlas-menu"><section><h2>Database</h2><a href="/characters">Characters</a><a href="/map">Locations</a><a href="/gta-6-main-missions">Main missions</a><a href="/gta-6-side-missions">Side missions</a><a href="/cheats">Cheats</a></section><section><h2>Explore</h2><a href="/">Home</a><a href="/news">News</a><a href="/guides">Guides</a></section></div></details><div class="mast-shortcuts"><a href="/map">Locations</a><a href="/gta-6-side-missions">Side missions</a></div></div></nav>
<main class="query-guide" id="main"><nav class="crumbs" aria-label="Breadcrumb"><a href="/">Home</a> › <a href="/map">Locations</a> › {title}</nav><p class="eyebrow">{entry['eyebrow']}</p><h1>{title}</h1><p class="lead">{html.escape(entry['intro'])}</p><figure><img src="/images/editorial/{entry['image']}" width="1600" height="900" alt="{entry['image_alt']}"><figcaption>Original conceptual illustration for OpenWorld Atlas; this is not an official game screenshot or a navigable map.</figcaption></figure><div class="query-grid"><article>{sections}<p class="mission-source">Source: <a href="{official}" target="_blank" rel="noopener noreferrer">Rockstar Games, Only in Leonida</a>. Regional names verified December 15, 2026. Rankings and route advice are OpenWorld Atlas editorial opinion.</p></article><aside class="query-aside"><h2>Continue exploring</h2><a href="/map">Open the GTA 6 locations atlas →</a><a href="/top-gta-6-locations">Top GTA 6 Locations →</a><a href="/gta-6-leonida-map-regions">Leonida map regions →</a><a href="/gta-6-towns-ranked">Towns ranked →</a><a href="/">OpenWorld Atlas homepage →</a></aside></div></main><footer><div class="footer-inner"><p>OpenWorld Atlas is an independent GTA VI editorial guide and is not affiliated with Rockstar Games.</p><a href="/editorial-standards">Editorial standards</a></div></footer></body></html>'''
    (root / f'{slug}.html').write_text(body,encoding='utf-8')

sitemap = root / 'sitemap.xml'
xml = sitemap.read_text(encoding='utf-8')
for entry in pages:
    loc = f'{base}/{entry["slug"]}'
    if f'<loc>{loc}</loc>' not in xml:
        xml = xml.replace('</urlset>',f'  <url><loc>{loc}</loc></url>\n</urlset>')
sitemap.write_text(xml,encoding='utf-8')

for path in [root/'index.html',root/'map.html',root/'top-gta-6-locations.html']:
    text=path.read_text(encoding='utf-8')
    marker='<!-- regional-query-guides -->'
    if marker not in text:
        links='<nav class="query-links" aria-label="More Leonida guides"><a href="/gta-6-leonida-map-regions">GTA 6 Leonida Map Regions</a> · <a href="/gta-6-towns-ranked">GTA 6 Towns Ranked</a> · <a href="/top-gta-6-locations">Top GTA 6 Locations</a></nav>'
        text=text.replace('</main>',marker+links+'</main>',1)
        path.write_text(text,encoding='utf-8')
