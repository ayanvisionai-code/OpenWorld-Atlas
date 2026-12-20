"""Refresh reviewed cheat inputs, official news and mission discovery links."""
import json
import re
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
def write(path,body): (ROOT/path).write_text(body,encoding='utf-8')
def read(path): return (ROOT/path).read_text(encoding='utf-8')

cheat_path='data/cheats.json'; data=json.loads(read(cheat_path))
# Inputs from PowerPyx's 61-cheat reference; exclude sequences with source typos
# and source collisions until another source or direct in-game check resolves them.
inputs={
 'Drunk':'UP LEFT RIGHT UP UP LEFT RIGHT UP LEFT RIGHT',
 'No Fall Damage':'DOWN UP UP UP UP UP UP UP DOWN',
 'Parachute':'RIGHT UP LEFT UP RIGHT UP LEFT UP RIGHT',
 'Repair Vehicle':'RIGHT DOWN DOWN RIGHT DOWN RIGHT RIGHT DOWN',
 'Unlimited Nitrous':'RIGHT DOWN DOWN RIGHT DOWN RIGHT RIGHT LEFT',
 'All Explosive Weapons':'RIGHT UP LEFT UP RIGHT UP LEFT UP LEFT',
 'Incendiary Ammo':'DOWN UP RIGHT DOWN LEFT DOWN UP RIGHT DOWN DOWN',
 'Exploding Bottles':'DOWN UP LEFT LEFT RIGHT DOWN DOWN UP LEFT',
 'Explosive Shotgun':'DOWN UP RIGHT DOWN LEFT DOWN UP RIGHT DOWN LEFT',
 'Hauners H-AT':'RIGHT UP LEFT UP RIGHT UP LEFT UP UP',
 'Interstate Ambulance':'LEFT UP RIGHT DOWN LEFT RIGHT RIGHT RIGHT',
 'Airboat 09':'LEFT UP RIGHT DOWN LEFT DOWN UP RIGHT',
 'Bravado Banshee':'LEFT UP RIGHT DOWN LEFT RIGHT UP LEFT',
 'Tuff BMX':'LEFT UP RIGHT DOWN LEFT LEFT UP RIGHT',
 'Nagasaki Carbon RS':'LEFT UP RIGHT DOWN LEFT LEFT UP UP',
 'Progen Emerus':'LEFT UP RIGHT DOWN LEFT RIGHT UP RIGHT',
 'Inflatable Flamingo':'LEFT UP RIGHT DOWN LEFT DOWN UP DOWN'
}
source='https://www.powerpyx.com/gta-6-all-cheats/'
for c in data['cheats']:
    if c['name'] in inputs:
        c['input']=inputs[c['name']].split()
        c['inputStatus']='PUBLISHED INPUT'
        if source not in c['sources']:c['sources'].append(source)
data['meta']['updated']='2026-12-15'
data['meta']['verificationNote']='Published third-party inputs checked 15 December 2026. Conflicting/typoed source sequences remain withheld; verify unlock conditions in game. No claim is made of a new official cheat update this week.'
data['howTo']=[
    'Finish the story, then check the Progress menu for the Cheats list. Each effect also has its own unlock requirement.',
    'Press Up on the D-pad to open the in-game phone.',
    'Hold L1 on PlayStation 5 or LB on Xbox, press R1 or RB, then enter the listed D-pad sequence in order.',
    'Check the entry’s unlock condition if a sequence does not work. Some published inputs are still being checked.',
    'Using a cheat disables saving and trophies or achievements for that play session; keep a clean save first.'
]
write(cheat_path,json.dumps(data,indent=2,ensure_ascii=False)+'\n')

news_path='data/news.json'; news=json.loads(read(news_path)); nid='official-gta-vi-score-justice-december-11-2026'
if not any(x['id']==nid for x in news['news']):
 news['news'].insert(0,{'id':nid,'title':'Rockstar releases the GTA VI Original Score by Justice',
 'date':'Dec 11, 2026','summary':'Rockstar says the Grand Theft Auto VI original score by Justice is available to stream and download. The announcement describes a 51-track album, with CD and vinyl editions.',
 'verification':'CONFIRMED','url':'/gta-6-original-score-by-justice','sources':['https://www.rockstargames.com/newswire/article/178oa87k22o9k5/grand-theft-auto-vi-original-score-by-justice-out-now']})
for item in news['news']:
    if item['id']==nid:item['url']='/gta-6-original-score-by-justice'
    if item['id']=='cheat-inputs-still-being-discovered-15-of-61-known':
        item['title']='Cheat input directory: 34 of 61 entries published'
        item['date']='Dec 15, 2026'
        item['summary']='Our source review lists 34 published button sequences. We withhold other inputs where the source has apparent typos or conflicting sequences; this is an editorial database update, not a newly announced Rockstar feature.'
        item['verification']='SUPPORTED'
write(news_path,json.dumps(news,indent=2,ensure_ascii=False)+'\n')
art=ROOT/'images/editorial/gta-6-original-score-by-justice.png'
if not art.exists():
    import shutil
    shutil.copyfile(ROOT/'images/editorial/newsroom-desk.png',art)

missions='missions.html'; s=read(missions)
s=re.sub(r'<title>.*?</title>','<title>GTA 6 Main Missions | OpenWorld Atlas</title>',s,count=1)
s=s.replace('GTA VI mission and story records shown only after claim-specific review and editorial approval.','Explore GTA 6 main missions and story chapters, with a separate sourced guide to optional side missions and Strangers & Freaks.')
s=s.replace('<h1>Story &amp; missions</h1>','<h1>GTA 6 Main Missions</h1>')
s=s.replace('Explore the chapter files, mission objectives and story progression.','Explore the story chapters and main missions. Optional side quests have their own dedicated guide.')
anchor='<div id="missions-root"'
intro='<div class="callout info"><strong>Looking for optional quests?</strong> Our <a href="/gta-6-side-missions">GTA 6 Side Missions guide</a> groups 68 named missions and stages by contact, with individual walkthroughs for reviewed quests.</div>'
if '/gta-6-side-missions' not in s:
    if anchor in s:s=s.replace(anchor,intro+anchor,1)
    else:s=s.replace('<main class="wrap" id="main">','<main class="wrap" id="main">'+intro,1)
write(missions,s)

cheat_page='cheats.html';s=read(cheat_page)
s=re.sub(r'<title>.*?</title>','<title>GTA 6 Cheat Codes | OpenWorld Atlas</title>',s,count=1)
s=s.replace('Published GTA VI cheat claims are shown only after claim-specific source review and editorial approval.','Browse 61 reported GTA 6 cheats, published input sequences, unlock requirements and source notes. Check any unverified sequence before using it.')
s=s.replace('<h1>The code directory</h1>','<h1>GTA 6 Cheat Codes</h1>')
s=s.replace('Filter the original research by effect, unlock condition or category. Open a record to inspect its sources.','Browse the published codes by effect, unlock condition or category. Some sequences remain under review where sources conflict.')
needle='<section id="directory">'
explainer='<p class="lead" style="margin:24px 0 32px;max-width:850px">The current reference lists 61 cheats, but entering one requires the story and that specific unlock condition. Use the in-game phone and the L1/LB plus R1/RB controls described below. Published inputs with apparent typos or conflicts are deliberately left unfilled until checked. Cheats can disable saving and achievements for that session. No new Rockstar cheat announcement was found in the last-week official news review. <a href="https://www.powerpyx.com/gta-6-all-cheats/" target="_blank" rel="noopener noreferrer">Review the source list</a>.</p>'
if 'The current reference lists 61 cheats' not in s:s=s.replace(needle,explainer+'\n  '+needle,1)
if 'id="cheat-howto"' not in s:s=s.replace('<section id="directory">','<section aria-labelledby="using-cheats"><h2 id="using-cheats">How to enter GTA 6 cheat codes</h2><div id="cheat-howto"></div></section>\n  <section id="directory">',1)
s=re.sub(r'("name":")GTA VI Cheat Code Research[^\"]*OpenWorld Atlas"',r'\1GTA 6 Cheat Codes | OpenWorld Atlas"',s,count=1)
s=s.replace('description":"Published GTA VI cheat claims are shown only after claim-specific source review and editorial approval."','description":"Browse 61 reported GTA 6 cheats, published input sequences, unlock requirements and source notes. Check any unverified sequence before using it."')
s=s.replace('/app.js?v=9','/app.js?v=10')
write(cheat_page,s)

news_page='news.html';s=read(news_page)
s=re.sub(r'<title>.*?</title>','<title>Latest GTA 6 News | OpenWorld Atlas</title>',s,count=1)
s=s.replace('Source-led GTA VI news and updates shown after editorial review.','Latest GTA 6 news with dated source links, including Rockstar’s December 11 original-score announcement and the latest verified game updates.')
s=s.replace('<h1>The news desk</h1>','<h1>Latest GTA 6 News</h1>')
s=s.replace('/app.js?v=9','/app.js?v=10')
write(news_page,s)

index='index.html';s=read(index)
section='''<section class="home-feed" aria-labelledby="side-missions-home-heading" style="margin:56px auto;max-width:1160px;padding:32px;border:1px solid rgba(255,255,255,.15);border-radius:22px;background:linear-gradient(115deg,#2a213b,#221f2b)"><p class="eyebrow">GTA VI field guide</p><h2 id="side-missions-home-heading">Follow every side story</h2><p>Browse the named optional questlines by chapter and contact, then open a sourced walkthrough for each reviewed mission.</p><a class="btn" href="/gta-6-side-missions">Explore GTA 6 side missions →</a> <a class="btn ghost" href="/missions">Main missions →</a></section>'''
if 'id="side-missions-home-heading"' not in s:
    pos=s.find('<section class="atlas-categories"')
    if pos==-1:pos=s.find('</main>')
    if pos==-1:raise RuntimeError('Missing homepage anchor')
    s=s[:pos]+section+'\n'+s[pos:]
write(index,s)
sitemap='sitemap.xml';s=read(sitemap)
loc='https://www.openworldatlas.online/gta-6-original-score-by-justice'
if loc+'</loc>' not in s:s=s.replace('</urlset>','  <url><loc>'+loc+'</loc></url>\n</urlset>')
write(sitemap,s)
print('Updated cheat inputs:',len(inputs),'official news: 1; homepage and main mission links added')
