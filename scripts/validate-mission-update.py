"""Check the published mission release's local links, schema and data shape."""
import json
import re
from pathlib import Path
from xml.etree import ElementTree

root = Path(__file__).resolve().parents[1]
pages = [root/'gta-6-side-missions.html',root/'gta-6-original-score-by-justice.html']
pages += list(root.glob('gta-6-side-mission-*.html'))
assert len(pages) == 11, len(pages)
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
