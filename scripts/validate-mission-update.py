"""Check the published mission release's local links, schema and data shape."""
import json
import re
from pathlib import Path
from xml.etree import ElementTree

root = Path(__file__).resolve().parents[1]
pages = [root/'gta-6-side-missions.html',root/'gta-6-original-score-by-justice.html']
pages += list(root.glob('gta-6-side-mission-*.html'))
assert len(pages) == 71, len(pages)
doc = ElementTree.parse(root/'sitemap.xml')
urls = {el.text for el in doc.iter('{http://www.sitemaps.org/schemas/sitemap/0.9}loc')}
for page in pages:
    content=page.read_text(encoding='utf-8')
    assert content.count('<h1>') == 1, page.name
    assert 'https://www.openworldatlas.online/'+page.stem in urls,page.name
    assert (root/'images/editorial/gta-6-side-missions.png').is_file()
    schemas=re.findall(r'<script type="application/ld\+json">(.*?)</script>',content,re.S)
    assert len(schemas)==2,page.name
    [json.loads(block) for block in schemas]
    for img in re.findall(r'<img[^>]+src="(/images/editorial/[^"]+)"',content):
        assert (root/img.lstrip('/')).is_file(),(page.name,img)
    for dest in re.findall(r'href="(/[^"?#]*)"',content):
        if dest=='/':continue
        target=root/dest.lstrip('/')
        assert target.exists() or target.with_suffix('.html').exists(),(page.name,dest)
cheats=json.loads((root/'data/cheats.json').read_text(encoding='utf-8'))['cheats']
assert len(cheats)==61 and sum(bool(i.get('input')) for i in cheats)==34
news=json.loads((root/'data/news.json').read_text(encoding='utf-8'))['news']
assert any(i.get('url')=='/gta-6-original-score-by-justice' for i in news)
print('Validated',len(pages),'new pages, JSON-LD, sitemap, internal links, cheats and news')
main=(root/'gta-6-main-missions.html').read_text(encoding='utf-8')
side=(root/'gta-6-side-missions.html').read_text(encoding='utf-8')
home=(root/'index.html').read_text(encoding='utf-8')
assert main.count('<h1>GTA 6 Main Missions</h1>') == 1
assert main.count('class="main-mission-card"') == 118
assert 'id="missions-root"' not in main
assert '<h1>GTA 6 Side Missions</h1>' in side and side.count('class="mission-card"') > 10
assert side.count('Read mission guide →') == 69
assert 'href="/gta-6-side-missions"' in main and 'href="/gta-6-main-missions"' in side
assert 'class="mission-home-card" href="/gta-6-main-missions"' in home
assert 'class="mission-home-card" href="/gta-6-side-missions"' in home
assert (root/'images/editorial/gta-6-main-missions.png').is_file()
assert 'https://www.openworldatlas.online/gta-6-main-missions' in urls
assert 'href="/gta-6-main-missions"' in home
assert 'href="/gta-6-side-missions"' in home
legacy=(root/'missions.html').read_text(encoding='utf-8')
assert 'noindex,follow' in legacy and 'gta-6-main-missions' in legacy
for page in (main,side):
    for block in re.findall(r'<script type="application/ld\+json">(.*?)</script>',page,re.S): json.loads(block)
print('Validated 118 static story entries, separate side cards, homepage discovery and directory schema')
