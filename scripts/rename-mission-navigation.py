"""Use the canonical main mission URL and expose side missions throughout the atlas."""
from pathlib import Path
import re

root = Path(__file__).resolve().parents[1]
changed = 0
for page in root.rglob('*.html'):
    if any(part.startswith('.') or part in ('node_modules', 'dist') for part in page.relative_to(root).parts):
        continue
    if page.name == 'missions.html':
        continue  # Legacy redirect page, with an intentional link to the new .html page.
    html = page.read_text(encoding='utf-8')
    original = html
    html = html.replace('href="/missions"', 'href="/gta-6-main-missions"')
    html = html.replace('href="missions.html"', 'href="/gta-6-main-missions"')
    html = html.replace('<a href="/gta-6-main-missions">Missions</a>',
                        '<a href="/gta-6-main-missions">Main missions</a><a href="/gta-6-side-missions">Side missions</a>')
    html = html.replace('<a href="/gta-6-main-missions">Main missions</a><a href="/gta-6-side-missions">Side missions</a><a href="/gta-6-side-missions">Side missions</a>',
                        '<a href="/gta-6-main-missions">Main missions</a><a href="/gta-6-side-missions">Side missions</a>')
    if html != original:
        page.write_text(html, encoding='utf-8')
        changed += 1

script = root / 'app.js'
content = script.read_text(encoding='utf-8')
script.write_text(content.replace('back: "/missions"', 'back: "/gta-6-main-missions"'), encoding='utf-8')
print('Updated mission URLs and browse navigation in', changed, 'HTML pages')
