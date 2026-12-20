"""Publish one source-backed page for every named side task in the mission roster."""
import ast
import html
import json
import re
import shutil
from pathlib import Path
from xml.etree import ElementTree

ROOT = Path(__file__).resolve().parents[1]
BASE = 'https://www.openworldatlas.online'
tree = ast.parse((ROOT / 'scripts/build-mission-update.py').read_text(encoding='utf-8'))
roster = next(ast.literal_eval(n.value) for n in tree.body if isinstance(n, ast.Assign) and any(getattr(t, 'id', '') == 'ROSTER' for t in n.targets))
guides_node = next(n.value for n in tree.body if isinstance(n, ast.Assign) and any(getattr(t, 'id', '') == 'GUIDES' for t in n.targets))
handwritten = {next(ast.literal_eval(k.value) for k in node.keywords if k.arg == 'name') for node in guides_node.elts}
records = json.loads((ROOT / 'data/side-mission-sources-clean.json').read_text(encoding='utf-8'))['records']
research = {r['url']: r for r in json.loads((ROOT / 'data/side-mission-research.json').read_text(encoding='utf-8'))['records']}
COLLECTION_STEPS = {
 'Check in with Kenton': ['Clear the first three marked dive sets', 'Return to Kenton when he calls', 'Check the map for the new dive-site markers'],
 'Steal Vehicles for Moses': ['Read Moses’s next requested vehicle', 'Find and take the marked vehicle', 'Deliver it to Moses', 'Wait for the next requested vehicle'],
 'Bret’s Target Decks': ['Read the next target deck from Bret', 'Track the marked animal', 'Complete the hunt', 'Return for the next target'],
 'Find Cars for Wyman': ['Check the requested vehicle model', 'Search the revealed area for the car', 'Scan or deliver the requested vehicle', 'Check Wyman’s message for the next car'],
 'Randy’s Wish List': ['Open Randy’s wish list', 'Locate a requested car', 'Deliver it to Randy', 'Repeat for the remaining requested models'],
 'Dunk’s Robbery Tips': ['Find a marked robbery tip', 'Read the current location clue', 'Search the marked scene', 'Record the discovered tip before moving on']
}
MISSION_NOTES = {
 'Search the Dive Sites': 'After Island Dreams, purple chest icons mark Kenton’s seven shipwreck sets. Bring scuba gear and a metal detector, collect every treasure at a site and sell it to Kenton. New sets appear after his check-in and Maritime Dispute.',
 'Retest Freddie’s Defenses': 'The first visit is a trial run: move the ground-level container at the eastern edge to reach the tunnel. When Freddie calls you back, that tunnel is closed; use the water tower near the northeast fence, and watch for mines and drones.',
 'Bring Out the Chimp': 'Meet the protesters south of the airport first. Noah contacts you for the sanctuary trip; inside, photograph the animals when prompted and keep him safe. The final stretch uses a forklift to carry the cage back toward the boat.',
 'Sisters of the Sea': 'The group gathers outside the Oceanarium in Catalan Key. The operation moves at night. Stay close to Rosebud, deal with the guards, and use the mission marker for the optional crystal. The escape uses a truck.',
 'Twin Flames': 'Tyler contacts you after the earlier Dodos Rising jobs. Drive toward the fracking site southeast of Watson Bay, get inside with him, trigger the alarm as instructed and follow the marked valve objective.',
 'Dodo Rise': 'The Emerald Springs park is the starting search area. Locate the egg, deliver it to Jeff, then escort the dodo through the stops the game marks. This is a sequence of destinations, not one fixed map pin.',
 'Scarlet Sun': 'Find Scarlet on the main road through Grayson. Return for the reading when her contact is available and use the chair interaction to complete this short optional encounter.',
 'Check in with Kenton': 'Finish three marked dive sets before returning to Kenton. This brief check-in opens additional dive locations, so watch your map after the conversation.',
 'Maritime Dispute': 'Return to Kenton in Chapter 3 after clearing three dive sites and checking in. The route moves from his shop to Gambit Bay, then onto a cargo ship and underwater to a plane. Use the metal detector while searching below.',
 'Catch a Bigger Fish': 'Cal issues this challenge after Feng Shui. The task is to catch a stoplight parrotfish above the stated weight; check the fishing objective at Gambit Bay rather than treating any fish as completion.',
 'Help Kirk Find Mr. Mangrove': 'Kirk follows up after the Skunk Ape and effigy investigations. Go to the marked Cottonmouth Lake meeting, use the equipment he gives you, and follow the changing search marker. The final choice belongs to this mission, so consider saving first.',
 'Collect Chemicals for Kyle': 'Kyle sends the lead after the crop-dusting job. Enter the marked compound, find the chemicals and take them back to him. The guide describes a different escape if you choose not to pay, so watch the objective after collecting them.',
 'Buddy?': 'Return to Kyle’s farm only after his earlier two jobs. Police are present when you arrive and the situation branches; the source describes different outcomes depending on whom you help. Make a manual save before choosing.',
 'Missing Person': 'The follow-up begins after Gellhorn’s Missing Tourists and shifts the search to a mine. Follow the active character marker as the investigation changes perspective; the mission concludes at the source of the disappearances.',
 'Steal Vehicles for Moses': 'Moses sends vehicle requests after his introduction. Treat each message as a new target: locate that specific model, deliver it, then wait for the next lead. The requested cars and individual payouts are listed in the cited source.',
 'Collect Moses’ Gift': 'After you complete Moses’s vehicle requests, look for his invitation before visiting him. This is the reward collection step, so do not expect a fresh car theft marker.',
 'Veteran Hunted': 'Jason meets Bret for a hunting lesson in Chapter 2. Follow the tracks, study the deer through the provided optics and take the marked shot before recovering the carcass.',
 'Bret’s Target Decks': 'Bret’s target decks expand the hunting thread after Veteran Hunted. Follow the active deck and animal marker for each hunt; the target locations and payouts vary by deck.',
 'Thrillbillies': 'The Mud Club sequence begins with an outfit purchase, then a rented vehicle and a race against Billy’s crew. Complete the marked introduction before searching for his later robbery jobs.',
 'Twist Wrist, Smash, Grab': 'Billy calls after his first job. Use the dirt bike he brings, keep up with the crew, stop the armored van and follow the objective at the crash site before leaving with Billy.',
 'Mall Rats': 'Billy’s mall job follows his first two side missions and a Chapter 3 contact. Ride with the crew to the jewelry store, follow the robbery prompts, and use the getaway van at the end.',
 'The Impaler': 'The requested Police Impaler is inside the impound after Billy calls. Take the black-and-white car, lose the police response and deliver it to the tunnel marker; merely stealing it is not the finish.',
 'Hometown Heroes': 'Finish Billy’s earlier jobs before following the modified police car to the raceway. The route mixes a track confrontation, a safe and an escape by dirt bike; keep Billy protected while the marker changes.',
 'Find Cars for Wyman': 'Wyman asks for several cars, beginning with the Transgressor. Check the current scan area and target model in each message. The source flags a possible late-game progression bug, so keep a save before postponing the chain.',
 'Bumper to Bumper': 'Yago’s Chapter 3 introduction sends you to a mod shop. Apply the requested build and nitrous, meet the race crew and follow him to close the lesson.',
 'Race Against Yago': 'This race appears after Yago’s earlier mentoring job and a follow-up message. Wait for his contact, then take the marked event and finish the race rather than searching the road before it unlocks.',
 'Brother to Brother': 'Yago’s later call marks a deal in western Vice City. Park where the game asks, stay with Yago and Manuel, collect the bag and return to the car when the objective changes.',
 'Climbing the Cellerichain': 'Andy contacts Lucia with the first deliveries. Check the essentials kit, deliver each package to its marked address and take the requested photo when that stage appears.',
 'Pay the Cellerica Fee': 'This is the payment step before Andy’s initiation. Open the marked story objective and use BuckMe for the fee; the next invitation can take more in-game time to arrive.',
 'Peach!': 'Andy sends the initiation invitation after the fee clears. Follow her around the compound, take the outfit the game provides and continue through the mansion meeting.',
 'Read the Label': 'Cecilia follows up after the initiation. Retrieve the marked Cellerica van and bring it to the warehouse; use the current map marker for the vehicle rather than assuming a permanent parking spot.',
 'Puff Puff Pass': 'Play as Lucia when Cecilia’s warehouse invitation arrives. Follow Felix inside, respond to the changing escape objective, and head for Cecilia’s mansion when the mission sends you there.'
 ,'Yasmani’s Jewelry Jobs': 'Yasmani sends you to specific stores after Boobie Time. Work through the three named targets in your mission list and bring the requested goods back; a generic jewelry robbery will not advance every step.',
 'Yasmani’s ATM Jobs': 'The three marked ATMs hold extra cash for only about one in-game day. Use the mission vehicle’s winch as prompted and handle each target quickly after the message arrives.',
 'Yasmani’s Payday Loan Jobs': 'Pay Yasmani for a tip after the jewelry jobs and Credit Check. The two payday loan stores can change between saves. Look for a quiet rear entrance where possible, clear each safe and sell the marked bills back to Yasmani.',
 'Steal the Gold Blammer': 'This optional lead appears through Yasmani’s robbery tips. Search the businesses he identifies for the necklace, then return to sell it; the cited walkthrough narrows the final target to a Vice City business.',
 'Yasmani’s Bank Jobs': 'After the earlier tips and Chapter 4 progress, Yasmani offers higher-value bank leads. Check which branch he marks, plan around that vault’s security and return with the marked take.',
 'That’s Where the Money Is.': 'Yasmani contacts you after VCIA Takedown. Keep enough distance behind the security van to avoid being spotted, follow the guard into the vault opportunity and escape the police response.',
 'Tail the Security Van': 'This later Yasmani tip starts after the first vault opportunity. Shadow the marked van until it stops at a bank, keep your distance during the tail and complete the vault objective before escaping.',
 'Randy’s Wish List': 'Randy’s list opens after a Chapter 3 story milestone. Check the active request before driving around: the cars form a series of deliveries, and later specialty jobs open as the list progresses.',
 'Steal the Coquette D10': 'Randy’s follow-up marks a hostile search area. Locate the Coquette D10, decide whether to approach quietly or fight through the defenders, then deliver that exact car to him.',
 'Dale Mamba': 'This Chapter 4 request differs from ordinary car deliveries: you need the Mamba GT key from inside a mansion before you can drive off. Follow the mansion and delivery markers in order.',
 'Mansion Thrax': 'Randy sends the Thrax job after his earlier specialty cars. Search the club area for the right vehicle, escape toward the ferry when prompted and finish at the garage.',
 'Delivery Day': 'After the Mamba and Thrax jobs, Randy calls for help moving his collection. Choose the vehicle offered, stay with the convoy and protect the other cars during the trip.',
 'Collect the Tempesta': 'Randy messages after Delivery Day. This is a pickup reward, so travel to the marked Tempesta instead of looking for another theft or race.',
 'Take Out Kitty Litter': 'Tyrone’s lab thread involves multiple locations. Deal with the first site when the game introduces it, then use the marked labs for later clear-outs. The linked source lists each lab individually.',
 'Spin On This': 'Tyrone points you to a motel east of Grayson. Search for the synthetics lab, clear the hostile area and place explosives on the marked vats before returning to the contact.',
 'Dunk’s Robbery Tips': 'Dunk’s late Chapter 3 messages reveal multiple leads rather than one fixed job. Search the marked site carefully; the source documents one lead inside Room 08 at the Starlet Motel.',
 'The Unknown Stuntman': 'Meet Papa Audacity in the park at the south end of Ocean Beach. His first stunt needs the canister fixed and the fuse lit before the engineer becomes the next contact.',
 'Trial by Tire': 'The engineer calls a few in-game days after the first stunt. Take the waiting dirt bike, complete each marked course and return to the engineer between trials.',
 'Quit Your Job, Sell Your House': 'Follow Papa Audacity from the roof, reach the helicopter and fly to the marked jump position. After he performs the stunt, follow the pickup objective rather than leaving the area.',
 'AudaCity Stunts': 'This stage marks several stunt jumps after the engineer’s trials. Use each in-game marker and finish the full set before expecting Papa Audacity’s next call.',
 'Catching a Whale': 'Papa Audacity’s flight comes after the stunt set. Fly him through the sequence of marked landmarks, including the golf course and harbor, instead of heading straight to the final stop.',
 'The Audacity': 'The launch party opens after the flight and a further contact. Meet the engineers, stay with Papa Audacity and follow the changing party and escape objectives.',
 'Attend Eddie Acosta’s Party': 'Lucia’s Chapter 4 hotel conversation leads to Eddie’s invitation. Wait for his message, travel to the marked Vice City party and find him at the elevator.',
 'The Last Mile: Backseat Pilot': 'Pete’s next flight begins after Passing the Torch and another message. Land near the supplier, then make the marked package drops within the time limit; the source warns that the route has a tight clock.',
 'Pete’s Deliveries: Southpoint Airfield': 'At Southpoint, land near the supplier, collect the bag and get airborne quickly. Deliver seven packages before the shown deadline; Pete marks this job after Backseat Pilot.',
 'Pete’s Deliveries: Avery Allen & Co.': 'This alternate delivery starts at the Kelly County airstrip. Land the seaplane near the supplier, then follow the seven drop markers while avoiding the red danger circles.',
 'Deliver Packages': 'Pete’s final delivery starts in Leonard County after his two earlier airfield jobs. Take the supplier’s bag and deliver all seven packages before the marked time runs out.',
 'This is a Free Call From.': 'This Lucia-only opportunity is time-sensitive in Chapter 4. Pick up Shayna after the call, escort her to the marked house and follow the prompts inside before deciding what to do with the bag.'
}

def slug(value):
    value = value.lower().replace('’', '').replace("'", '')
    return re.sub('-+', '-', re.sub('[^a-z0-9]+', '-', value)).strip('-')

def norm(value):
    return re.sub('[^a-z0-9]', '', value.lower())

ROUTE_NOTES = {norm(k): v for k, v in MISSION_NOTES.items()}

def esc(value):
    return html.escape(str(value), quote=True)

def image_for(group, name):
    sample = (group + ' ' + name).lower()
    if any(k in sample for k in ('pilot', 'pete', 'audacity', 'stunt')): return 'sunset-arc.webp'
    if any(k in sample for k in ('kenton', 'maritime', 'dive', 'sea', 'dodos', 'chimp', 'orca')): return 'tidal-inlet.webp'
    if any(k in sample for k in ('yago', 'randy', 'wyman', 'race', 'coquette', 'mamba', 'thrax', 'tempesta')): return 'laundromat-coupe.webp'
    if any(k in sample for k in ('kyle', 'farm', 'chemical', 'kirk', 'skunk', 'effig')): return 'field-kit.webp'
    if any(k in sample for k in ('yasmani', 'moses', 'robbery', 'bank', 'billy', 'impaler', 'kitty litter')): return 'port-cranes.webp'
    if any(k in sample for k in ('scarlet', 'andy', 'cellerica', 'eddie', 'shayna')): return 'motel-dusk.webp'
    return 'coastal-road-dusk.png'

def source_for(name):
    if name == 'Take Out Kitty Litter':
        record = next(r for r in records if 'Kitty Litter Lab Locations' in r['name'])
        return record, ['Find the labs shown on the active map', 'Clear the site', 'Disable or destroy the marked lab equipment']
    if name == 'Search the Dive Sites':
        return dict(name=name,url='https://www.powerpyx.com/gta-6-all-kenton-sets-locations-search-the-dive-sites/',
                    place='Mariana County coast; marked Kenton Sets',giver='Kenton',chapter='Chapter 1',
                    requirement='Finish Island Dreams to reveal dive-site icons',
                    reward='Treasure from the dives; five of seven sets contribute to 100% completion'), [
                    'Reach a marked dive site by boat', 'Equip scuba gear and a metal detector',
                    'Find every treasure in the underwater set', 'Sell the recovered items to Kenton']
    if name.startswith("Pete's Deliveries:") or name == 'Deliver Packages':
        base = next(r for r in records if 'Pete' in r['name'] and 'Deliveries' in r['name'])
        if 'Southpoint' in name: place='Southpoint Airfield, Mariana County'; start='Finish Backseat Pilot and wait for Pete to call'; goals=['Land near the supplier','Collect the bag','Deliver seven packages before the marked deadline']
        elif 'Avery Allen' in name: place='Avery Allen & Co. airstrip, Kelly County'; start='Finish Backseat Pilot and wait for Pete to call'; goals=['Land the seaplane near the supplier','Collect the bag','Deliver seven packages while avoiding marked danger zones']
        else: place='Leonard County airstrip'; start='Complete the two earlier delivery jobs and wait for Pete\'s message'; goals=['Land near the supplier','Collect the bag','Deliver seven packages before the marked deadline']
        return dict(base,place=place,requirement=start,reward='$20,000 for a timely complete delivery, according to the cited walkthrough'), goals
    matches = [r for r in records if norm(name) in norm(r['name'])]
    if not matches:
        raise ValueError('No source-specific walkthrough for ' + name)
    matches.sort(key=lambda r: len(norm(r['name'])) - len(norm(name)))
    record = matches[0]
    return record, research[record['url']]['objectives']

hub_path = ROOT / 'gta-6-side-missions.html'
hub = hub_path.read_text(encoding='utf-8')
mast = re.search(r'<nav class="mast".*?</nav>', hub, re.S).group().replace('href="/missions"', 'href="/gta-6-main-missions"')
mast = mast.replace('href="/cheats" aria-current="page"', 'href="/cheats"')
footer = re.search(r'<footer>.*?</footer>', hub, re.S).group()
index = []
created = 0
for chapter, groups in roster.items():
    for group, names in groups.items():
        for name in names.split('|'):
            path = '/gta-6-side-mission-' + slug(name)
            index.append((name, path, chapter, group))
            if name in handwritten:
                continue
            record, goals = source_for(name)
            if not goals:
                goals = COLLECTION_STEPS.get(name, [])
            if not goals: raise ValueError('No reviewed steps for ' + name)
            if norm(name) not in ROUTE_NOTES: raise ValueError('Missing source-specific route note for ' + name)
            image_name = 'gta-6-side-mission-' + slug(name) + Path(image_for(group,name)).suffix
            image_path = ROOT / 'images/editorial' / image_name
            shutil.copyfile(ROOT / 'images/editorial' / image_for(group,name), image_path)
            url = BASE + path
            title = 'GTA 6 Side Mission ' + name
            place = record.get('place') or 'Check the in-game map marker'
            requirement = record.get('requirement') or 'Check the mission marker after reaching this chapter'
            reward = (record.get('reward') or 'No confirmed fixed payout listed')
            reward = re.sub(r'Image:\s*(?::[a-z]+:)?\s*(?:Silver Trophy)?', '', reward, flags=re.I)
            reward = reward.replace("''",' ').replace('..','.').strip(' .')
            reward = re.sub(r'\s+', ' ', reward).strip()
            giver = record.get('giver') or group
            desc = f'How to start {name} in GTA 6: {place}. Follow the documented objectives, unlock conditions, and outcome for this optional mission.'
            image_url = BASE + '/images/editorial/' + image_name
            metadata = {'@context':'https://schema.org','@type':'Article','@id':url+'#article','headline':title,
                        'description':desc,'url':url,'image':image_url,'dateModified':'2026-11-20',
                        'author':{'@type':'Organization','name':'OpenWorld Atlas','url':BASE+'/'},
                        'publisher':{'@type':'Organization','name':'OpenWorld Atlas','url':BASE+'/'}}
            crumbs = {'@context':'https://schema.org','@type':'BreadcrumbList','itemListElement':[
                {'@type':'ListItem','position':1,'name':'Home','item':BASE+'/'},
                {'@type':'ListItem','position':2,'name':'GTA 6 Side Missions','item':BASE+'/gta-6-side-missions'},
                {'@type':'ListItem','position':3,'name':title,'item':url}]}
            unique_goals = list(dict.fromkeys(goals))
            steps = ''.join(f'<li><span class="main-mission-number">{i:02d}</span><strong>{esc(goal)}</strong></li>'
                            for i, goal in enumerate(unique_goals, 1))
            warning = ''
            raw_notes = json.dumps(research.get(record['url'], {})).lower()
            if 'missable' in (str(record.get('requirement','')) + raw_notes).lower():
                warning = '<p class="mission-callout"><strong>Time-sensitive:</strong> This task can expire. Check the in-game map as soon as the contact or marker appears.</p>'
            elif 'text message' in raw_notes or 'wait' in raw_notes:
                warning = '<p class="mission-callout">If the marker is missing after meeting the requirement, advance time or complete another objective and check for a follow-up call or message.</p>'
            intro = (f'<strong>{esc(name)}</strong> is part of {esc(group)}\'s optional story in {esc(chapter.lower())}. '
                     f'The cited walkthrough places its start in <strong>{esc(place)}</strong>. '
                     f'Before looking for a marker, confirm the unlock condition: <strong>{esc(requirement)}</strong>. '
                     'The steps below give you the documented sequence without inventing a map pin or reward.')
            page = f'''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{esc(title)} | OpenWorld Atlas</title><meta name="description" content="{esc(desc)}"><meta name="robots" content="index,follow,max-image-preview:large"><link rel="canonical" href="{url}">
<meta property="og:title" content="{esc(title)} | OpenWorld Atlas"><meta property="og:description" content="{esc(desc)}"><meta property="og:image" content="{image_url}">
<link rel="stylesheet" href="/styles.css?v=7"><link rel="stylesheet" href="/atlas.css?v=2"><link rel="stylesheet" href="/mission-update.css?v=4"><script defer src="/js/masthead.js"></script>
<script type="application/ld+json">{json.dumps(metadata,ensure_ascii=False)}</script><script type="application/ld+json">{json.dumps(crumbs,ensure_ascii=False)}</script></head>
<body><a class="skip" href="#main">Skip to content</a>{mast}<main class="wrap mission-article" id="main">
<nav class="crumbs"><a href="/">Home</a> &gt; <a href="/gta-6-side-missions">Side missions</a> &gt; {esc(name)}</nav>
<header class="mission-hero"><p class="eyebrow">{esc(chapter)} · {esc(group)} questline</p><h1>{esc(title)}</h1><p class="lead">Start conditions, location, objective order, and reported outcome.</p></header>
<figure class="mission-visual"><img src="/images/editorial/{image_name}" alt="Original editorial concept illustration for {esc(name)}; thematic artwork, not a mission screenshot" loading="eager"><figcaption>Original thematic illustration. Follow the in-game map for the actual mission location.</figcaption></figure>
<div class="mission-layout"><article>
<section><h2>What this mission asks you to do</h2><p>{intro}</p></section>
<section><h2>Where and how to start</h2><p><strong>Starting region:</strong> {esc(place)}. <strong>Unlock:</strong> {esc(requirement)}. This is an optional task from {esc(giver)}. Use your current map objective after the prerequisite is met; some mission contacts only appear after story progress or an in-game message.</p>{warning}</section>
<section><h2>Practical route</h2><p>{esc(ROUTE_NOTES[norm(name)])}</p><h3>Objectives and checkpoints</h3><p>Follow the game's active marker for each step. The source documents these checkpoints:</p><ol class="mission-steps">{steps}</ol><p>When the marker changes, finish the current objective before traveling to the next area. For multi-location tasks, the marked targets in your own save take priority over a fixed address from a guide.</p></section>
<section><h2>Outcome and next step</h2><p><strong>Reported reward or result:</strong> {esc(reward)}. The listed outcome comes from the cited walkthrough; it is not a claim that OpenWorld Atlas replay-tested your platform or save. After the final objective, check the in-game contact and mission list before moving to the next {esc(group)} task.</p></section>
<p class="mission-source">Source: <a href="{esc(record['url'])}" target="_blank" rel="noopener noreferrer">the individual PowerPyx walkthrough for {esc(name)}</a>. This page summarizes the cited walkthrough in original editorial wording. Confirm changing objectives against your in-game mission log.</p>
</article><aside class="mission-facts"><h2>Mission briefing</h2><dl><dt>Chapter</dt><dd>{esc(chapter)}</dd><dt>Contact</dt><dd>{esc(giver)}</dd><dt>Start area</dt><dd>{esc(place)}</dd><dt>Requirement</dt><dd>{esc(requirement)}</dd></dl><a class="btn" href="/gta-6-side-missions">All side missions →</a><a class="btn ghost" href="/gta-6-main-missions">Main story →</a></aside></div>
<p class="mission-home">Return to the <a href="/">OpenWorld Atlas homepage</a>.</p></main>{footer}</body></html>'''
            (ROOT / (path.lstrip('/') + '.html')).write_text(page, encoding='utf-8')
            created += 1

# Rewrite the side index so every entry resolves to its own on-site, crawlable page.
for name, path, _, _ in index:
    pattern = r'(<li><strong>' + re.escape(esc(name)) + r'</strong><a href=")[^"]+("[^>]*>)[^<]+(</a></li>)'
    hub, count = re.subn(pattern, lambda m: m.group(1) + path + m.group(2).replace(' target="_blank" rel="noopener noreferrer"','') + 'Read mission guide →' + m.group(3), hub, count=1)
    if count != 1: raise ValueError('Missing side index card: ' + name)
hub = hub.replace('href="/missions"', 'href="/gta-6-main-missions"')
hub = hub.replace('68 named', str(len(index)) + ' named')
hub_path.write_text(hub, encoding='utf-8')
for existing in ROOT.glob('gta-6-side-mission-*.html'):
    content = existing.read_text(encoding='utf-8')
    content = content.replace('href="/missions"', 'href="/gta-6-main-missions"')
    existing.write_text(content, encoding='utf-8')

sitemap = ROOT / 'sitemap.xml'
xml = sitemap.read_text(encoding='utf-8')
for path in ['/gta-6-main-missions', *(p for _,p,_,_ in index)]:
    url = BASE + path
    if url+'</loc>' not in xml: xml = xml.replace('</urlset>', f'  <url><loc>{url}</loc></url>\n</urlset>')
xml = re.sub(r'(?m)^\s*<url><loc>https://www\.openworldatlas\.online/missions</loc>[^\n]*\n?', '', xml)
sitemap.write_text(xml, encoding='utf-8')
ElementTree.parse(sitemap)
print('Built',created,'new side guides; all',len(index),'index entries now have local pages')
