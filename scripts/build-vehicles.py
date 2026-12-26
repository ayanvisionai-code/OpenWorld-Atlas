"""Build the directory, profiles and sitemap using the per-model WebP photos."""
import json, re, statistics
from html import escape as esc
from pathlib import Path
from urllib.parse import urlsplit, quote

root = Path(__file__).resolve().parents[1]
origin = 'https://www.openworldatlas.online'
vehicles = json.loads((root/'data/vehicles.json').read_text(encoding='utf8'))['vehicles']
folder = root/'garage'
images = root/'images/garage'
for directory in [folder,images]:
    directory.mkdir(exist_ok=True)
directory = root/'vehicles.html'
template = directory.read_text(encoding='utf8')
head = template.split('<title>')[0]
styles = template[template.index('<link rel="preconnect"'):template.index('<link rel="stylesheet" href="/garage.css"')].replace('href="styles.css','href="/styles.css')
nav = template[template.index('<body>'):template.index('<main')]
foot = template[template.index('<footer>'):].replace('src="js/', 'src="/js/')
assert len({v['id'] for v in vehicles}) == len(vehicles)
def link(v):
    return '/garage/'+v['id']
def art(v):
    return '/images/garage/'+v['id']+'.webp'
def version(v):
    return v.get('collection') or ('Extra' if v.get('bonus') else 'Base model')
def fee(v):
    if v.get('storageRestricted'):return 'Unavailable'
    return f"${v['registration']:,}" if v['registration'] else 'Not listed'
def schema(obj):
    return '<script type="application/ld+json">'+json.dumps(obj,ensure_ascii=False).replace('<',r'\u003c')+'</script>'
def page(path,title,desc,ld,main,image=''):
    meta = f"""<title>{esc(title)}</title>
<meta name="description" content="{esc(desc)}">
<meta name="robots" content="index, follow, max-image-preview:large">
<link rel="canonical" href="{origin}{path}">
<meta property="og:url" content="{origin}{path}">
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(desc)}">
<meta property="og:type" content="website">
"""
    if image:
        meta+=f'<meta property="og:image" content="{origin}{image}">\n'
    return head+meta+styles+'<link rel="stylesheet" href="/garage.css">'+schema(ld)+'</head>\n'+nav+'<main id="main" class="wrap garage">'+main+'</main>\n'+foot

def card(v):
    return f"""<a class="motor" href="{link(v)}"><img loading="lazy" width="506" height="250" src="{art(v)}" alt=""><div><small>{esc(v['category'])} · {esc(version(v))}</small><strong>{esc(v['name'])}</strong><span>Speed {str(v['speed'])+'/10' if v['speed'] else '—'} · Registration {fee(v)}</span></div></a>"""

metrics={'speed':'Speed','acceleration':'Acceleration','traction':'Road handling','offRoad':'Off-road handling','strength':'Strength'}
def profile(v):
    name=esc(v['name'])
    category=v['category']
    tag=esc(version(v))
    pool=[p for p in vehicles if p['category']==category and p!=v]
    related=sorted(pool,key=lambda p:(p['manufacturer']!=v['manufacturer'],abs((p['speed'] or 0)-(v['speed'] or 0)),p['name']))[:3]
    if v.get("collection"):
        same_set = [p for p in vehicles if p!=v and p.get("collection")==v["collection"]]
        related = sorted(same_set,key=lambda p:(p["category"]!=category,abs((p["speed"] or 0)-(v["speed"] or 0))))[:3]
    if not related:related=[p for p in vehicles if p['category']=='Boats'][:3]
    compare=[]
    ratings=''
    for k,label in metrics.items():
        score=v[k]
        if score is not None:
            others=[p[k] for p in pool if p[k] is not None]
            if others:
                mid=statistics.median(others)
                compare.append((abs(score-mid),f'{label} is {score:.1f}/10. The median for the other {len(others)} rated entries in {category} is {mid:.1f}/10.'))
        value=f'<meter min="0" max="10" value="{score}"></meter> {score:.1f}/10' if score is not None else 'Not published'
        ratings+=f'<dt>{label}</dt><dd>{value}</dd>'
    compare.sort(reverse=True)
    comparison=' '.join(x[1] for x in compare[:2])
    if v.get('collection'):
        group=[p for p in vehicles if p.get('collection')==v['collection']]
        comparison+=f' {name} is one of {len(group)} vehicles in the {tag} set. <a href="/vehicles?set={esc(quote(v["collection"]))}">Browse the set →</a>'
    if v.get("alternateRatings"):
        alt = ", ".join(f"{k.lower()} {score:.1f}" for k,score in v["alternateRatings"].items())
        comparison += f" Published figures differ. This table uses MagGTA. GTAnswers lists {alt} out of ten."
    if v["id"]=="fathom-fr36":
        comparison+=" The 187.48 mph run was recorded with the Hot Rod Build Elite kit. The stock result shown above is from the same test."
    if v.get("storageRestricted"):
        cost_note="Reported as ineligible for registration. Driving it does not add it to your permanent garage."
    elif v["registration"]:
        cost_note="To keep it, take it to Moses from Chapter 2 or a Pay ’n’ Spray from Chapter 3. Check the fee before you confirm."
        if v.get("collection"):cost_note+=" Registration can replace the Standout name and plate."
    else:
        cost_note="A registration fee is the cost to keep a vehicle. No listed fee means eligibility and cost are unresolved."
    facts={'Category':category,'Manufacturer':v['manufacturer'],'Model year':v.get('year'),'Seats':v.get('seats'),'Tracker':v.get('security')}
    info=''.join(f'<dt>{label}</dt><dd>{esc(raw or "Unconfirmed")}</dd>' for label,raw in facts.items() if raw or label=='Manufacturer')
    top=f"{v['topSpeed']} mph · stock, one reported test" if v['topSpeed'] else 'No verified mph test'
    sources=''.join(f'<li><a href="{esc(url)}">{urlsplit(url).hostname.removeprefix("www.")} ↗</a></li>' for url in dict.fromkeys(v['sources']))
    how=esc(v['acquisition'])
    description=f"GTA 6 {v['name']} ({category}). "+(f"Speed {v['speed']}/10, acceleration {v['acceleration']}/10. " if v['speed'] else '')+v['acquisition']
    if len(description)>160:description=description[:156].rsplit(' ',1)[0].rstrip('.,')+'…'
    title=f"GTA 6 {v['name']} – "+('Stats & Location' if 'Search area:' in how else 'Vehicle Guide')
    url=origin+link(v)
    ld={'@context':'https://schema.org','@graph':[
      {'@type':'WebPage','name':title,'url':url,'description':description,'image':origin+art(v),'inLanguage':'en','isPartOf':{'@type':'WebSite','name':'OpenWorld Atlas','url':origin+'/'},'citation':v['sources'],'about':{'@type':'Thing','name':v['name']}},
      {'@type':'BreadcrumbList','itemListElement':[{'@type':'ListItem','position':i,'name':label,'item':origin+href} for i,(label,href) in enumerate([('Home','/'),('Vehicles','/vehicles'),(v['name'],link(v))],1)]}]}
    main=f"""
<nav class="crumbs"><a href="/">Home</a> › <a href="/vehicles">Vehicles</a> › {name}</nav>
<div class="specgrid"><div><small>GTA 6 · {esc(category)} · {tag}</small><h1>{name}</h1>
<h2>How to get it</h2><p>{how}</p><p class="small">Reported · <a href="#sources">View sources</a></p></div>
<figure><img width="506" height="250" src="{art(v)}" alt="AI-generated vehicle concept inspired by {name}"><figcaption>AI-generated concept · In-game appearance may differ</figcaption></figure></div>
<div class="specgrid"><section><h2>Vehicle details</h2><dl>{info}<dt>Purchase price</dt><dd>No retail price listed</dd><dt>Registration</dt><dd>{fee(v)}</dd></dl>
<p>{cost_note}</p></section>
<section><h2>Performance</h2><dl>{ratings}<dt>Top speed</dt><dd>{top}</dd><dt>Braking</dt><dd>Separate rating unavailable</dd></dl>
<p>Ratings use a ten-point scale. Road handling measures control, not stopping distance.</p></section></div>
<p>{comparison}</p><h2>Compare vehicles</h2><div class="motors">{''.join(card(p) for p in related)}</div>
<section id="sources"><h2>Sources</h2><ul>{sources}</ul></section><a href="/vehicles">← All GTA 6 vehicles</a>"""
    return page(link(v),title,description,ld,main,art(v))

# Check the complete asset set before writing any pages.
missing = [v['id'] for v in vehicles if not (root/art(v).lstrip('/')).is_file()]
if missing:
    raise FileNotFoundError(f"Missing {len(missing)} garage photos: {missing[:5]}")

for v in vehicles:
    assert re.fullmatch('[a-z0-9-]+',v['id'])
    (folder/(v['id']+'.html')).write_text(profile(v),encoding='utf8')

sections=''
for cat in sorted(set(v['category'] for v in vehicles)):
    group=sorted([v for v in vehicles if v['category']==cat],key=lambda v:v['name'])
    links=''.join(f'<a href="{link(v)}">{esc(v["name"])}</a>' for v in group)
    sections+=f'<details><summary>{esc(cat)} · {len(group)}</summary><div>{links}</div></details>\n'
featured = ["truffade-thrax","nagasaki-carbon-rs","shitzu-squalo","hauners-p996-lazer","driveshaft-banshee","hauners-rhino-tank","tuff-bmx","nagasaki-sea-sparrow","vapid-dominator-buggy","mtl-pumper","bravado-banshee","crest-kayak"]
intro=template[template.index('<section class="home-feed">'):].split('</section>')[0]+'</section>'
main=f"""
<nav class="crumbs"><a href="/">Home</a> › Vehicles</nav>
<header class="directory-cover"><div><h1>GTA 6 vehicles</h1><p>Compare 277 base models, 281 Standouts and two extras by class, speed rating and registration fee.</p></div><figure><img src="/images/editorial/laundromat-coupe.webp" alt=""><figcaption>Atlas illustration</figcaption></figure></header>
<div id="garage-filters" hidden></div><p id="garage-count" role="status"></p>
<div class="motors" id="garage-list">{''.join(card(v) for v in sorted(vehicles,key=lambda v:featured.index(v['id']) if v['id'] in featured else 100)[:12])}</div>
<button class="btn ghost" id="garage-more" hidden>Show more vehicles</button>
<p class="small">Vehicle photos are AI-generated visual references. Ratings and sightings come from published guides. Check each profile for sources and gaps in the data.</p>
{intro}
<section class="vehicle-index"><h2>All vehicles by class</h2>{sections}</section>
<script defer src="/js/garage.js?v=2"></script>"""
title='GTA 6 Vehicle List – Cars, Bikes, Boats & Aircraft | OpenWorld Atlas'
desc='Find GTA 6 vehicles by model, manufacturer and class. Compare speed, acceleration, handling and registration fees, then check locations and unlock conditions.'
directory.write_text(page('/vehicles',title,desc,{'@context':'https://schema.org','@type':'CollectionPage','name':title,'url':origin+'/vehicles','description':desc},main),encoding='utf8')
sitemap=root/'sitemap.xml'
xml=re.sub(r'  <url><loc>https://www.openworldatlas.online/garage/.*?</url>\n','',sitemap.read_text(encoding='utf8'))
sitemap.write_text(xml.replace('</urlset>',''.join(f'  <url><loc>{origin}{link(v)}</loc></url>\n' for v in vehicles)+'</urlset>'),encoding='utf8')
