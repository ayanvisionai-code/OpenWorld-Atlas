"""Add visible, static mission category links to site discovery surfaces."""
from pathlib import Path
import re

root = Path(__file__).resolve().parents[1]
home = root / 'index.html'
text = home.read_text(encoding='utf-8')
section = '''<section class="home-feed mission-home-discovery" aria-labelledby="side-missions-home-heading">
  <div class="section-heading"><div><span class="eyebrow">GTA VI mission guides</span><h2 id="side-missions-home-heading">Choose your next mission.</h2></div></div>
  <p class="section-deck">Follow the main story by chapter, or find optional jobs by the person who gives them to you.</p>
  <div class="mission-home-grid">
    <a class="mission-home-card" href="/missions"><img src="/images/editorial/gta-6-main-missions.png" alt="Original editorial concept art of a neon coastal waterfront" width="1448" height="1086" loading="lazy"><span><small>Story guide</small><strong>Main missions</strong><em>Browse the chapter-by-chapter story directory &rarr;</em></span></a>
    <a class="mission-home-card" href="/gta-6-side-missions"><img src="/images/editorial/gta-6-side-missions.png" alt="Original editorial concept art of a tropical waterfront" width="1448" height="1086" loading="lazy"><span><small>Optional guide</small><strong>Side missions</strong><em>Browse questlines and sourced walkthroughs &rarr;</em></span></a>
  </div>
</section>'''
pattern = r'<section class="home-feed(?: mission-home-discovery)?" aria-labelledby="side-missions-home-heading".*?</section>'
text, count = re.subn(pattern, section, text, count=1, flags=re.S)
if count != 1: raise RuntimeError('Home mission section missing')
text = text.replace('<a href="/missions">Missions</a>', '<a href="/missions">Main missions</a><a href="/gta-6-side-missions">Side missions</a>')
text = text.replace('<h3>Missions</h3>', '<h3>Main missions</h3>')
if '/mission-update.css' not in text:
    text = text.replace('</head>', '<link rel="stylesheet" href="/mission-update.css?v=3"></head>')
home.write_text(text, encoding='utf-8')

guides = root / 'guides.html'
text = guides.read_text(encoding='utf-8')
text = text.replace('<a href="/missions">Missions</a>', '<a href="/missions">Main missions</a><a href="/gta-6-side-missions">Side missions</a>')
guides.write_text(text, encoding='utf-8')
