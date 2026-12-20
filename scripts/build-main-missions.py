"""Render the main-story mission directory as crawlable HTML, independent of JS."""
from pathlib import Path
from collections import defaultdict
import html,json,re

root=Path(__file__).resolve().parents[1]
payload=json.loads((root/'data/main-mission-index.json').read_text(encoding='utf-8'))
rows=[item for item in payload['missions'] if item['name']!='Endings']
groups=defaultdict(list)
for item in rows: groups[item['chapter']].append(item['name'])
source=payload['source']

old=(root/'gta-6-main-missions.html' if (root/'gta-6-main-missions.html').exists() else root/'missions.html').read_text(encoding='utf-8')
mast=re.search(r'<nav class="mast".*?</nav>',old,re.S).group()
mast=mast.replace('href="/missions"','href="/gta-6-main-missions"')
mast=mast.replace('<a href="/missions" aria-current="page">Missions</a>','<a href="/missions" aria-current="page">Main missions</a><a href="/gta-6-side-missions">Side missions</a>')
mast=mast.replace('<a href="/missions">Missions</a>','<a href="/missions" aria-current="page">Main missions</a><a href="/gta-6-side-missions">Side missions</a>')
mast=mast.replace('<a href="/news">News</a><a href="/setup">Setup planner</a>','<a href="/missions" aria-current="page">Main missions</a><a href="/gta-6-side-missions">Side missions</a><a href="/news">News</a><a href="/setup">Setup planner</a>')
footer=re.search(r'<footer>.*?</footer>',old,re.S).group()
meta={'@context':'https://schema.org','@type':'CollectionPage','@id':'https://www.openworldatlas.online/gta-6-main-missions#webpage',
      'name':'GTA 6 Main Missions','url':'https://www.openworldatlas.online/gta-6-main-missions',
      'description':'Browse the GTA 6 main story mission entries by chapter. Optional missions and Strangers & Freaks have a separate directory.',
      'isPartOf':{'@type':'WebSite','name':'OpenWorld Atlas','url':'https://www.openworldatlas.online/'}}
crumb={'@context':'https://schema.org','@type':'BreadcrumbList','itemListElement':[
      {'@type':'ListItem','position':1,'name':'Home','item':'https://www.openworldatlas.online/'},
      {'@type':'ListItem','position':2,'name':'GTA 6 Main Missions','item':'https://www.openworldatlas.online/gta-6-main-missions'}]}
head='''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>GTA 6 Main Missions | OpenWorld Atlas</title><meta name="description" content="GTA 6 main missions organized by chapter, from the prologue to the finale. Browse the main story separately from optional side missions.">
<meta name="robots" content="index,follow,max-image-preview:large"><link rel="canonical" href="https://www.openworldatlas.online/gta-6-main-missions">
<meta property="og:title" content="GTA 6 Main Missions | OpenWorld Atlas"><meta property="og:description" content="Find GTA 6 main story missions by chapter, with a separate side mission directory.">
<meta property="og:image" content="https://www.openworldatlas.online/images/editorial/gta-6-main-missions.png">
<link rel="stylesheet" href="/styles.css?v=7"><link rel="stylesheet" href="/atlas.css?v=2"><link rel="stylesheet" href="/mission-update.css?v=2"><script defer src="/js/masthead.js"></script>
<script type="application/ld+json">'''+json.dumps(meta,ensure_ascii=False)+'''</script><script type="application/ld+json">'''+json.dumps(crumb,ensure_ascii=False)+'''</script></head>'''
chapter_html=[]
for ch,names in groups.items():
    # Names are editorially reviewed from the source index. The parenthetical
    # field is the starting-map label when one was published.
    cards=[]
    for n,name in enumerate(names,1):
        caption='Story entry'
        marker=re.search(r'\(([^()]{4,75})\)',name)
        if marker: caption='Map prompt: '+marker.group(1)
        cards.append('<li class="main-mission-card"><span class="main-mission-number">'+str(n).zfill(2)+'</span>'
                     +'<div><strong>'+html.escape(name)+'</strong><small>'+html.escape(caption)+'</small></div></li>')
    chapter_id=ch.lower().replace(' ','-')
    chapter_html.append(f'<section class="main-chapter" id="{chapter_id}"><details open><summary><span>{html.escape(ch)}</span><span>{len(names)} story entries</span></summary><ol class="main-mission-list">'+''.join(cards)+'</ol></details></section>')

body=f'''<body><a class="skip" href="#main">Skip to content</a>{mast}
<main class="wrap mission-article main-directory" id="main"><nav class="crumbs"><a href="/">Home</a> › Main missions</nav>
<header class="mission-hero"><p class="eyebrow">OpenWorld Atlas · Story guide</p><h1>GTA 6 Main Missions</h1><p class="lead">Follow the main story from the prologue through five chapters. Every entry below is listed directly on this page so you can browse without waiting for a data feed to load.</p></header>
<figure class="mission-visual"><img src="/images/editorial/gta-6-main-missions.png" alt="Original concept art of a tropical waterfront at night" width="1448" height="1086"><figcaption>Original editorial concept art; not an in-game screenshot.</figcaption></figure>
<nav class="mission-switch" aria-label="Mission directories"><span class="is-active" aria-current="page">Main missions</span><a href="/gta-6-side-missions">Explore side missions →</a></nav>
<section class="mission-intro"><h2>Find your next story objective</h2><p>This directory follows the published story walkthrough and leaves out entries explicitly marked optional. It includes short required story steps as well as full missions, so the number of rows is higher than some counts of playable missions. The exact order can vary as contacts and chapters unlock; follow your in-game map and story recap to confirm where you are.</p><p>The separate <a href="/gta-6-side-missions">GTA 6 side missions page</a> groups optional questlines by giver. Shirley’s Chapter 1 errands, Kirk’s swamp trail, and the other Strangers &amp; Freaks belong there. This page is for main story progression only. Chapter names and mission labels below may contain spoilers.</p></section>
<nav class="mission-jump" aria-label="Jump to story chapter">{''.join(f'<a href="#{ch.lower().replace(" ","-")}">{html.escape(ch)}</a>' for ch in groups)}</nav>
{''.join(chapter_html)}
<p class="mission-source">Story roster checked against <a href="{source}" target="_blank" rel="noopener noreferrer">PowerPyx’s GTA VI full walkthrough</a> (reviewed 15 December 2026). Some publishers group short mandatory steps into the surrounding mission, so their totals differ.</p>
<div class="pager"><a class="btn" href="/gta-6-side-missions">Go to Side Missions →</a><a class="btn ghost" href="/">OpenWorld Atlas homepage →</a></div></main>{footer}</body></html>'''
(root/'gta-6-main-missions.html').write_text(head+body,encoding='utf-8')
(root/'missions.html').write_text('''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="robots" content="noindex,follow"><meta http-equiv="refresh" content="0;url=/gta-6-main-missions.html"><link rel="canonical" href="https://www.openworldatlas.online/gta-6-main-missions"><title>GTA 6 Main Missions | OpenWorld Atlas</title></head><body><p>This directory has moved to <a href="/gta-6-main-missions.html">GTA 6 Main Missions</a>.</p></body></html>''',encoding='utf-8')
import shutil
shutil.copyfile(root/'images/editorial/mission-waterfront.png',root/'images/editorial/gta-6-main-missions.png')
print('Wrote',sum(len(v) for v in groups.values()),'static main-story entries across',len(groups),'chapters')
