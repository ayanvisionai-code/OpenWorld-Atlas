"""Build a sourced side-mission index and focused walkthroughs for the Atlas."""
import html
import json
import re
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BASE = 'https://www.openworldatlas.online'
INDEX_SOURCE = 'https://www.powerpyx.com/gta-6-all-strangers-freaks-side-missions/'

# The group roster comes from the cited independent walkthrough. A card without a
# reviewed local walkthrough points at that source rather than a thin invented page.
ROSTER = {
 'Any chapter': {
  'Dr. Merle': 'The Final Flush', 'Freddie': 'Retest Freddie’s Defenses',
  'Dodos Rising': 'Bring Out the Chimp|Sisters of the Sea|Twin Flames|Dodo Rise',
  'Scarlet': 'Scarlet Sun'},
 'Chapter 1': {
  'Shirley': 'Get Shirley’s Rum|Steal the Scooter',
  'Kenton': 'Search the Dive Sites|Check in with Kenton|Maritime Dispute',
  'Cal': 'Catch a Bigger Fish',
  'Kirk': 'Search for the Skunk Ape|Search for Tree Effigies|Help Kirk Find Mr. Mangrove'},
 'Chapter 2': {
  'Kyle': 'Check Out McKittrick Farm|Collect Chemicals for Kyle|Buddy?',
  'Alvan': 'Gellhorn’s Missing Tourists|Missing Person',
  'Moses': 'Steal Vehicles for Moses|Collect Moses’ Gift',
  'Bret Vogel': 'Veteran Hunted|Bret’s Target Decks',
  'Billy': 'Thrillbillies|Twist Wrist, Smash, Grab|Mall Rats|The Impaler|Hometown Heroes',
  'Wyman': 'Find Cars for Wyman'},
 'Chapter 3': {
  'Yago': 'Join a Street Race|Bumper to Bumper|Race Against Yago|Brother to Brother',
  'Andy': 'Climbing the Cellerichain|Pay the Cellerica Fee|Peach!|Read the Label|Puff Puff Pass',
  'Yasmani': 'Yasmani’s Jewelry Jobs|Yasmani’s ATM Jobs|Yasmani’s Payday Loan Jobs|Steal the Gold Blammer|Yasmani’s Bank Jobs|That’s Where the Money Is…|Tail the Security Van',
  'Randy': 'Randy’s Wish List|Steal the Coquette D10|Dale Mamba|Mansion Thrax|Delivery Day|Collect the Tempesta',
  'Tyrone': 'Take Out Kitty Litter|Spin On This', 'Dunk': 'Dunk’s Robbery Tips',
  'Papa Audacity': 'The Unknown Stuntman|Trial by Tire|Quit Your Job, Sell Your House|AudaCity Stunts|Catching a Whale|The Audacity'},
 'Chapter 4': {'Eddie Acosta': 'Attend Eddie Acosta’s Party',
  'Pilot Pete': 'The Last Mile: Passing the Torch|The Last Mile: Backseat Pilot|Pete\'s Deliveries: Southpoint Airfield|Pete\'s Deliveries: Avery Allen & Co.|Deliver Packages',
  'Shayna': 'This is a Free Call From…'}
}

# Reviewed, source-specific facts. Do not infer an exact map pin from a region.
# Each step is original editorial phrasing rather than a reproduced walkthrough.
GUIDES = [
 dict(name='The Final Flush',group='Dr. Merle',chapter='Any chapter',place='Tequesta, Vice City; meet at Frank’s Waffles',
  start='Scan a No Flusher poster, answer the resulting message with “TRUTH”, then follow the marker to Frank’s Waffles.',
  task='Ride with Dr. Merle to the Gloriana Key treatment facility, enter without alerting workers and locate the tracker. The final route goes below the facility.',
  outcome='Permanent stamina increase; this questline counts toward Strangers & Freaks.',tip='A poster near a Watson Bay campground is one reported starting lead; posters also appear by bathrooms.',
  source='https://www.powerpyx.com/gta-6-the-final-flush-meet-at-franks-waffles-walkthrough/'),
 dict(name='Get Shirley’s Rum',group='Shirley',chapter='Chapter 1',place='Key Lento, Mariana County',
  start='After the opening errands, approach Shirley near Jason’s home and agree to pick up rum. Do this before Tourist Trap, when her optional missions disappear.',
  task='Visit the marked Three Sheets Liquor store, ask the clerk for Shirley’s rum, and return it to her.',
  outcome='A focus and professional-criminal-rating increase is reported; the mission is not required for full completion.',tip='This is missable in Chapter 1. Leave it for later and the quest may no longer appear.',
  source='https://www.powerpyx.com/gta-6-get-shirleys-rum-walkthrough/'),
 dict(name='Steal the Scooter',group='Shirley',chapter='Chapter 1',place='Key Lento, Mariana County',
  start='Complete Get Shirley’s Rum, wait about a day in game, and return when Shirley calls Jason over. Finish before Tourist Trap.',
  task='Find Peggy’s scooter across the water behind Shirley’s home, take it from the driveway and drive it into Shirley’s porch.',
  outcome='Finishes Shirley’s short questline. No separate cash reward is listed.',tip='Shirley’s requests are optional and missable; the scooter is parked near the neighboring house.',
  source='https://www.powerpyx.com/gta-6-steal-the-scooter-walkthrough/'),
 dict(name='Search for the Skunk Ape',group='Kirk',chapter='Chapter 1',place='Flyer in Hamlet; night meeting near Pelican River, Mariana County',
  start='Read a Skunk Ape flyer, such as the one at Skeeter’s bar in Hamlet, then call Kirk from the newly added phone contact. Visit the swamp marker at night.',
  task='Follow Kirk’s drone, inspect the feeding site and claw marks, then follow the trail and return to his truck.',
  outcome='$1,000. Opens Kirk’s longer Mr. Mangrove questline.',tip='The meeting is night only; sleeping advances the clock if the marker is unavailable.',
  source='https://www.powerpyx.com/gta-6-search-for-the-skunk-ape-walkthrough/'),
 dict(name='Search for Tree Effigies',group='Kirk',chapter='Chapter 1',place='Pelican Valley, Mariana County',
  start='Finish Search for the Skunk Ape and wait for Kirk’s follow-up text. The game marks a swamp search area.',
  task='Inspect three carved tree effigies inside the search area. Any order works; the third inspection completes this stage.',
  outcome='Advances Kirk’s Mr. Mangrove questline; no separate reward is listed.',tip='Use the marked search area, not an invented single pin: the three objects sit at different points within it.',
  source='https://www.powerpyx.com/gta-6-search-for-tree-effigies-locations-walkthrough/'),
 dict(name='Check Out McKittrick Farm',group='Kyle',chapter='Chapter 2',place='Starlet Motel and nearby airstrip, Kelly County',
  start='Read Kyle’s pilot-job flyer outside the Starlet Motel reception, then travel to the marked nearby farm airstrip.',
  task='Accept Kyle’s request, take off in the crop duster, spray the indicated field, land on the runway and speak to him.',
  outcome='$400 and Kyle’s contact added to the phone; later quests follow after he reaches out.',tip='The target field is marked during the flight, so follow the current marker rather than a fixed coordinate.',
  source='https://www.powerpyx.com/gta-6-check-out-mckittrick-farm-walkthrough/'),
 dict(name='Gellhorn’s Missing Tourists',group='Alvan',chapter='Chapter 2',place='Port Gellhorn, Kelly County',
  start='Inspect a missing-person poster in Port Gellhorn. One is at the Starlet Motel office; another is reported outside a local 24/7 store.',
  task='Inspect the photographs in the building north of Moses’ shop and visit the pond, junkyard and trailer-park clue locations.',
  outcome='Reports the three discoveries and unlocks Missing Person, the follow-up in this questline. No immediate cash reward is listed.',tip='If the motel office is closed, use a different poster in Port Gellhorn.',
  source='https://www.powerpyx.com/gta-6-gellhorns-missing-tourists-walkthrough/'),
 dict(name='Join a Street Race',group='Yago',chapter='Chapter 3',place='Salton, Vice City',
  start='Finish Dealer’s Choice, wait for Manuel’s group message and follow the street-race marker as Jason.',
  task='Rent a vehicle from the three offered choices and finish the introductory race to meet Yago.',
  outcome='Placement determines the prize; the cited walkthrough reports $3,000 for first place. Opens Yago’s later missions.',tip='Vehicle rental costs $600–$900 in the cited guide; the highest-priced option has stronger stats.',
  source='https://www.powerpyx.com/gta-6-join-a-street-race-walkthrough/'),
 dict(name='The Last Mile: Passing the Torch',group='Pilot Pete',chapter='Chapter 4',place='Sundown Private Airfield, Leonard County',
  start='After Pool Day, take Pilot Pete’s phone call as Jason and visit the marked airfield.',
  task='Search the hangar, take Pete’s plane, make the marked deliveries and return the aircraft to the hangar.',
  outcome='$12,000; Pete offers more flight jobs later.',tip='Follow the marked drop sites; the aircraft route is mission-specific, so a static map would mislead.',
  source='https://www.powerpyx.com/gta-6-the-last-mile-passing-the-torch-recover-petes-plane-walkthrough/')
]

ROUTE_NOTES = {
 'The Final Flush': 'The first useful clue is the poster, rather than the restaurant. Scan one before heading to Tequesta; otherwise there is no reason for the contact to message you. After the reply, the Frank’s Waffles meeting starts a trip well outside the diner. Stay with Merle as he directs the drive toward Gloriana Key. At the facility, the reported walkthrough recommends avoiding the workers while you reach the marked building. Once inside, pay attention to the upper walkway and its control console: operating that console opens the way into the lower area. This route is more useful than placing an arbitrary pin at the diner alone. The reward is attached to completing the full sequence, including the final passage through the facility. Check your map again after Merle leaves the diner; the meeting place and the later facility are different destinations.',
 'Get Shirley’s Rum': 'This is an early errand with a real deadline. The important trigger is Shirley herself near Jason’s Key Lento home, not a random liquor shop purchase. Agree to help her, then use the store marker that appears for Three Sheets Liquor. At the counter, interact with the clerk to request her particular rum before returning to the house. The published walkthrough also notes an unrelated lead at the rear of the shop; you can leave that for later without changing the errand. If you are trying to clear optional Chapter 1 content, finish Shirley’s request before beginning Tourist Trap. Her little sequence is an easy one to overlook if you push through the story markers first.',
 'Steal the Scooter': 'This follow-up is tied to Shirley’s earlier request, so do not search for it on a fresh save before getting her rum. Give the game time to advance, then revisit the neighbor when she calls out. The target scooter is across the water from her house. You can use the road around the inlet rather than trying to carry anything across on foot. Once you reach the nearby driveway, take the scooter and return by road. The job ends after you park it inside Shirley’s porch; merely arriving outside does not finish the objective. As with the rum errand, the sequence closes when you advance beyond the early chapter window. Complete both together if you want to see Shirley’s full story.',
 'Search for the Skunk Ape': 'This quest begins with an object in the world: read Kirk’s flyer and make the call it enables. Skeeter’s bar in Hamlet is one documented place to find one. The swamp encounter itself is restricted to night, so a missing daytime marker is not proof you missed the quest. When you meet Kirk at his truck, follow the drone and inspect the evidence in the marked search area. The published route identifies a feeding site and tree markings before the search turns into a chase. Keep a flashlight handy for the darker woodland sections. After inspecting the tree at the edge of the route, head back toward Kirk’s truck to finish this first chapter of his longer story.',
 'Search for Tree Effigies': 'A finished first Kirk mission is only part of the requirement. Wait until he sends the next message; doing another task or advancing the clock can give that contact time to appear. The map then highlights an area around Pelican Valley rather than a single object. Your job is to find and inspect three effigies carved into trees within that area. The published guide says they can be examined in any order, so you can sweep the swamp systematically instead of trying to follow a fixed sequence. Once the third is inspected, this stage closes and the Mr. Mangrove thread can continue. There is no extra cash listed for this step, so the real outcome is progression through Kirk’s questline.',
 'Check Out McKittrick Farm': 'Begin outside the motel reception, where Kyle’s flyer introduces the pilot job. The farm airstrip lies nearby, but the flyer is what marks the objective on your map. At the airstrip, speak with Kyle and accept the job before boarding the crop duster. Take off along the strip and watch for the field marker as he moves into position. The spray option is selected from the equipment wheel during the flight; guide the plane over the marked crops, then return and land. The mission does not finish in midair. Speak to Kyle after leaving the aircraft to collect the payment and add him as a contact. His next requests arrive later, so you can move on rather than circling the farm.',
 'Gellhorn’s Missing Tourists': 'The investigation starts when you examine a missing-person notice. The Starlet Motel office is one reported starting point, with another notice outside a Port Gellhorn convenience store if the office is unavailable. Once the objective appears, the first clue stop is a building north of Moses’ shop. Look at the photographs inside before traveling to the places they suggest. The cited walkthrough separates the search into a pond between town and airstrip, a junkyard east of the local repair shop, and a trailer area by the water tower. Report the discoveries as the game prompts you. When all three locations have been dealt with, a follow-up objective points back to the earlier building. This is an investigation, so use the photographs and current marker rather than a guessed single destination.',
 'Join a Street Race': 'The trigger belongs to the Chapter 3 story. After Dealer’s Choice, Manuel adds Jason to a message thread and the race marker follows. Travel to Salton and choose among the available rental vehicles. The guide lists a different rental cost for each option; a quicker car may improve your chances, but it costs more to enter. The objective is to finish the race, with the placement affecting the payout. Yago becomes the important contact after the finish, even though the initial invitation came through Manuel. That makes this event a gateway to a longer optional questline, not simply another repeatable road event. If no marker has appeared, complete the required story mission and allow time for the message before searching the streets.',
 'The Last Mile: Passing the Torch': 'Pilot Pete contacts Jason after a Chapter 4 story milestone. The call sends you to his airfield, where the hangar search starts the delivery job. Inspect the marked area before boarding the plane; the cited walkthrough notes a backroom in the hangar. Once airborne, follow the destinations marked during the mission and release each package at the indicated point. The drop sites form a route rather than one permanent map pin, so keep the in-game marker in view. After completing the deliveries, return the aircraft to its designated hangar and leave it there to close the mission. The $12,000 payment is for this first task; subsequent Pete jobs have their own conditions and should not be treated as this mission’s reward. Check the objective text before taking off so you do not leave the airfield before searching the hangar. The later delivery missions begin through Pete’s follow-up contact, not this starting marker.'
}

def slug(name):
    return re.sub(r'-+', '-', re.sub('[^a-z0-9]+','-',name.lower().replace('’','').replace('…',''))).strip('-')

template = (ROOT/'cheats.html').read_text(encoding='utf-8')
mast = re.search(r'<nav class="mast".*?</nav>',template,re.S).group()
mast = mast.replace('<a href="/missions">Missions</a>', '<a href="/missions">Main missions</a><a href="/gta-6-side-missions" aria-current="page">Side missions</a>')
mast = mast.replace('<a href="/news">News</a><a href="/setup">Setup planner</a>', '<a href="/missions">Main missions</a><a href="/gta-6-side-missions">Side missions</a><a href="/news">News</a><a href="/setup">Setup planner</a>')
footer = re.search(r'<footer>.*?</footer>',template,re.S).group()
style = '<link rel="stylesheet" href="/styles.css?v=7"><link rel="stylesheet" href="/atlas.css?v=2"><link rel="stylesheet" href="/mission-update.css?v=1"><script defer src="/js/masthead.js"></script>'
art_root = ROOT/'images/editorial'
# Existing original concept art, reused and correctly named for this editorial guide.
shutil.copyfile(art_root/'coastal-road-dusk.png', art_root/'gta-6-side-missions.png')

def esc(x): return html.escape(x,quote=True)
def head(title,desc,path,image,kind='Article'):
    url=BASE+path
    ld={'@context':'https://schema.org','@type':kind,'@id':url+'#article','headline':title,'description':desc,'url':url,
        'image':BASE+image,'author':{'@type':'Organization','name':'OpenWorld Atlas','url':BASE+'/'},
        'publisher':{'@type':'Organization','name':'OpenWorld Atlas'},'dateModified':'2026-12-15',
        'isPartOf':{'@type':'WebSite','name':'OpenWorld Atlas','url':BASE+'/'}}
    crumbs={'@context':'https://schema.org','@type':'BreadcrumbList','itemListElement':[
        {'@type':'ListItem','position':1,'name':'Home','item':BASE+'/'},
        {'@type':'ListItem','position':2,'name':'GTA 6 Side Missions','item':BASE+'/gta-6-side-missions'}]}
    if path!='/gta-6-side-missions': crumbs['itemListElement'].append({'@type':'ListItem','position':3,'name':title,'item':url})
    return ('<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
            f'<title>{esc(title)} | OpenWorld Atlas</title><meta name="description" content="{esc(desc)}"><meta name="robots" content="index, follow, max-image-preview:large">'
            f'<link rel="canonical" href="{url}"><meta property="og:title" content="{esc(title)} | OpenWorld Atlas"><meta property="og:description" content="{esc(desc)}">'
            f'<meta property="og:image" content="{BASE+image}"><meta property="og:url" content="{url}">{style}'
            f'<script type="application/ld+json">{json.dumps(ld,ensure_ascii=False)}</script><script type="application/ld+json">{json.dumps(crumbs,ensure_ascii=False)}</script></head>')

image='/images/editorial/gta-6-side-missions.png'
GUIDE_ART = {
 'The Final Flush':'mission-waterfront.png',
 'Get Shirley’s Rum':'motel-dusk.webp',
 'Steal the Scooter':'coastal-road-dusk.png',
 'Search for the Skunk Ape':'tidal-inlet.webp',
 'Search for Tree Effigies':'port-cranes.webp',
 'Check Out McKittrick Farm':'field-kit.webp',
 'Gellhorn’s Missing Tourists':'guide-map-desk.png',
 'Join a Street Race':'laundromat-coupe.webp',
 'The Last Mile: Passing the Torch':'location-marina.png'
}
guide_lookup={x['name']:x for x in GUIDES}
guide_urls={x['name']: '/gta-6-side-mission-'+slug(x['name']) for x in GUIDES}
for g in GUIDES:
    title='GTA 6 Side Mission '+g['name']; url=guide_urls[g['name']]
    source_art=GUIDE_ART[g['name']]
    individual_image='/images/editorial/'+url.lstrip('/')+Path(source_art).suffix
    shutil.copyfile(art_root/source_art,ROOT/individual_image.lstrip('/'))
    desc=f"Start {g['name']} in {g['place']}. Read the requirements, objectives, reported outcome and source notes for this GTA 6 side mission."
    steps=[('Where and how to start',g['start']),('What to do',g['task']),('Outcome and reward',g['outcome']),('Before you leave',g['tip'])]
    article=''.join(f'<section><h2>{esc(h)}</h2><p>{esc(p)}</p></section>' for h,p in steps)
    article+=f'<section><h2>A practical route</h2><p>{esc(ROUTE_NOTES[g["name"]])}</p></section>'
    body=f'''<body><a class="skip" href="#main">Skip to content</a>{mast}<main class="wrap mission-article" id="main">
    <nav class="crumbs"><a href="/">Home</a> › <a href="/gta-6-side-missions">Side missions</a> › {esc(g['name'])}</nav>
    <header class="mission-hero"><p class="eyebrow">{esc(g['chapter'])} · {esc(g['group'])} questline</p><h1>{esc(title)}</h1><p class="lead">{esc(desc)}</p></header>
    <figure class="mission-visual"><img src="{individual_image}" alt="Original editorial illustration accompanying the {esc(g['name'])} mission guide"><figcaption>Original conceptual illustration; no gameplay imagery or exact mission map is shown.</figcaption></figure>
    <div class="mission-layout"><article><p><strong>Quick answer:</strong> {esc(g['start'])} {esc(g['outcome'])}</p>{article}
    <p>Locations and rewards above are based on the independently published walkthrough cited below. Follow the current in-game objective marker when it appears, as that is more precise than an unverified map pin. This guide keeps the practical route, prerequisites and result together so you can check the mission before setting out.</p>
    <p class="mission-source">Source: <a href="{esc(g['source'])}" rel="noopener noreferrer" target="_blank">PowerPyx mission walkthrough</a>. Reviewed 15 December 2026.</p></article>
    <aside class="mission-facts"><h2>Mission at a glance</h2><dl><dt>Questline</dt><dd>{esc(g['group'])}</dd><dt>Available</dt><dd>{esc(g['chapter'])}</dd><dt>Start area</dt><dd>{esc(g['place'])}</dd></dl><a class="btn" href="/gta-6-side-missions">Browse all side missions →</a><a class="btn ghost" href="/missions">Main missions →</a></aside></div>
    <p class="mission-home">Continue exploring the <a href="/">OpenWorld Atlas homepage</a> for more GTA VI guides and news.</p></main>{footer}</body></html>'''
    (ROOT/(url.lstrip('/')+'.html')).write_text(head(title,desc,url,individual_image)+body,encoding='utf-8')

sections=[]
for chapter,groups in ROSTER.items():
    cards=[]
    for group,entries in groups.items():
        links=[]
        for name in entries.split('|'):
            if name in guide_urls: href=guide_urls[name]; label='Read mission guide →'; external=''
            else: href=INDEX_SOURCE;label='See source roster ↗';external=' target="_blank" rel="noopener noreferrer"'
            links.append(f'<li><strong>{esc(name)}</strong><a href="{esc(href)}"{external}>{label}</a></li>')
        cards.append(f'<article class="mission-card"><span class="eyebrow">{esc(chapter)} · {esc(group)}</span><h3>{esc(group)} questline</h3><ul>{"".join(links)}</ul></article>')
    sections.append(f'<section id="{slug(chapter)}"><h2>{esc(chapter)}</h2><div class="mission-grid">{"".join(cards)}</div></section>')

hub_title='GTA 6 Side Missions'; hub_desc='Explore the GTA 6 side missions by chapter and quest giver, with practical starting requirements, outcomes and sourced walkthroughs for reviewed missions.'
hub=f'''<body><a class="skip" href="#main">Skip to content</a>{mast}<main class="wrap mission-article" id="main"><nav class="crumbs"><a href="/">Home</a> › <a href="/missions">Missions</a> › Side missions</nav>
<header class="mission-hero"><p class="eyebrow">OpenWorld Atlas · Missions</p><h1>{hub_title}</h1><p class="lead">{hub_desc}</p></header>
<figure class="mission-visual"><img src="{image}" alt="Original editorial concept art of a palm-lined coastal road at dusk" width="1672" height="941"><figcaption>Editorial concept illustration, not an official game screenshot or a literal mission map.</figcaption></figure>
<nav class="mission-switch" aria-label="Mission directories"><a href="/missions">Explore main missions →</a><span class="is-active" aria-current="page">Side missions</span></nav>
<div class="mission-intro"><p>GTA 6 side missions are easiest to track by who gives them to you. Some begin with a flyer, poster or call; others appear only after you advance a chapter. This roster brings those threads together and points you to a mission guide when we have checked its starting condition, route and outcome.</p><p>Start with a quest giver, then look at the listed chapter. The in-game map distinguishes story missions from optional objectives; a side task may have a different marker. Some strands pause until the contact texts or calls you again. Do other activities while you wait instead of assuming the mission has disappeared.</p><p><strong>Watch for missable errands:</strong> Shirley’s Chapter 1 requests and certain later optional jobs can expire. The cited independent walkthrough notes which strands count toward the Strangers &amp; Freaks achievement. This is a curated roster of named questlines and tasks, rather than a claim that every repeatable activity is a separate story mission. Where a local guide is still in review, the card links to the published source roster; we do not fill gaps with invented map pins or rewards.</p></div>
<nav class="mission-jump" aria-label="Jump to chapter">{''.join(f'<a href="#{slug(c)}">{esc(c)}</a>' for c in ROSTER)}</nav>
{''.join(sections)}<p class="mission-source">Roster checked against <a href="{INDEX_SOURCE}" rel="noopener noreferrer" target="_blank">PowerPyx’s Strangers &amp; Freaks mission list</a> on 15 December 2026. Rockstar’s <a href="https://www.rockstargames.com/VI">official GTA VI page</a> confirms the game and platforms. We separately review each detailed walkthrough.</p>
<div class="pager"><a class="btn" href="/missions">See main story missions →</a><a class="btn ghost" href="/cheats">Browse cheat codes →</a></div><p class="mission-home">Back to the <a href="/">OpenWorld Atlas homepage</a>.</p></main>{footer}</body></html>'''
(ROOT/'gta-6-side-missions.html').write_text(head(hub_title,hub_desc,'/gta-6-side-missions',image,'CollectionPage')+hub,encoding='utf-8')

sitemap=ROOT/'sitemap.xml';xml=sitemap.read_text(encoding='utf-8');
for path in ['/gta-6-side-missions',*guide_urls.values()]:
    item=BASE+path
    if item+'</loc>' not in xml:
        xml=xml.replace('</urlset>',f'  <url><loc>{item}</loc></url>\n</urlset>')
sitemap.write_text(xml,encoding='utf-8')
print('Built side mission hub and',len(GUIDES),'reviewed individual guides; roster entries:',sum(len(v.split('|')) for g in ROSTER.values() for v in g.values()))
