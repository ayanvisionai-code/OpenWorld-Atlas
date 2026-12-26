"""Check indexable pages, garage links and duplicate metadata."""
from pathlib import Path
import json, html, re, collections
import xml.etree.ElementTree as ET

root=Path(__file__).resolve().parents[1]
urls=[x.text for x in ET.parse(root/'sitemap.xml').iterfind('.//{*}loc')]
assert len(urls)==len(set(urls))
paths=[p for directory in [root,root/'blog',root/'garage'] for p in directory.glob('*.html')]
metadata=collections.defaultdict(set)
index=(root/'vehicles.html').read_text(encoding='utf8')
issues=[]
seen=set()
photos=set()
for p in paths:
    src=p.read_text(encoding='utf8')
    if 'noindex' in src: continue
    url='https://www.openworldatlas.online/'+p.relative_to(root).with_suffix('').as_posix()
    if p.stem=='index':url=url.removesuffix('/index').rstrip('/')+('/' if p.parent==root else '')
    seen.add(url)
    for tag,pattern in [('title',r'<title>(.*?)</title>'),('h1',r'<h1\b[^>]*>(.*?)</h1>'),('description',r'<meta name="description" content="(.*?)"'),('canonical',r'<link rel="canonical" href="(.*?)"'),('og:url',r'<meta property="og:url" content="(.*?)"')]:
        values=re.findall(pattern,src,re.S|re.I)
        if len(values)!=1 or not values[0].strip() or values[0] in metadata[tag]:issues.append((p.name,tag))
        if tag in ['canonical','og:url'] and values!=[url]:issues.append((p.name,tag,values))
        metadata[tag].update(values)
    blocks=re.findall(r'<script[^>]+application/ld\+json[^>]*>(.*?)</script>',src,re.S)
    if not blocks:issues.append((p.name,'missing schema'))
    for b in blocks:
        obj=json.loads(b)
        if obj.get('url',url)!=url:issues.append((p.name,'schema URL'))
    if p.parent.name=='garage':
        photo=f'/images/garage/{p.stem}.webp'
        data=(root/photo.lstrip('/')).read_bytes()
        assert data.startswith(b'RIFF') and data[8:12]==b'WEBP' and len(data)>2000,photo
        assert data not in photos, f'Duplicate vehicle photo: {photo}'
        photos.add(data)
        assert f'src="{photo}"' in src and f'content="https://www.openworldatlas.online{photo}"' in src, photo
        assert not re.search(r'/images/garage/[^"]+\.svg',src),p
        if f'href="/garage/{p.stem}"' not in index:issues.append((p.name,'missing index link'))
        for slug in re.findall('href="/garage/([^"]+)"',src):
            assert (root/'garage'/(slug+'.html')).exists(),slug
print(len(seen),'pages',len(urls),'sitemap URLs',len(issues),'issues',issues[:8])
print('Sitemap differences:',list(seen.symmetric_difference(urls))[:8])
assert not issues and seen==set(urls)
