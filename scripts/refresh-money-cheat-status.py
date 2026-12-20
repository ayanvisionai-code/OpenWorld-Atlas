"""Keep the money-cheat research page consistent with its indexable summary."""

from pathlib import Path


page = Path(__file__).resolve().parents[1] / "blog" / "gta-6-money-cheat.html"
html = page.read_text(encoding="utf-8")
start = html.index('<main class="wrap">')
end = html.index("</main>", start) + len("</main>")

article = '''<main class="wrap">
<nav class="crumbs"><a href="/">Home</a> › <a href="/blog">Blog</a> › <span>Money cheat research</span></nav>
<article>
  <div class="page-head"><span class="updated">Reviewed December 15, 2026</span><h1>GTA VI Money Cheat: Research Status</h1></div>
  <p class="lead">Can you enter a money cheat in GTA VI? We cannot yet give you a button sequence or a payout that we have verified through direct testing. This page tracks what we know and what still needs checking.</p>

  <h2>What has been confirmed?</h2>
  <p><a href="https://www.rockstargames.com/VI">Rockstar's official GTA VI site</a> confirms the game is available on PlayStation 5 and Xbox Series X|S. It does not, by itself, establish a working money-cheat input, a dollar amount, or an unlock requirement. Lists shared by other sites can be useful leads, but repeating the same claim does not count as independent gameplay verification. For that reason, we have removed the specific code and payout previously published here.</p>

  <h2>How to check a reported input safely</h2>
  <p>First, identify the exact platform and game version in the report. Check whether the reporter shows the input being entered in the retail game, the game's response, and the resulting balance. A clip that only displays a code in text is not evidence that it works. If you try an unverified input yourself, make a separate save first and check the game's own warning or menu information before proceeding. We have not verified what a reported money cheat would do to saving, achievements, or trophies, so we cannot give a blanket assurance about those effects.</p>

  <h2>What should you avoid?</h2>
  <p>You do not need to give a website your Rockstar or console password to look up a cheat code. Treat a so-called money generator that requests account credentials, payment, or an executable download as unsafe. Claims about a PC cheat should also be checked against Rockstar's current platform information. Do not install a tool merely because a video promises unlimited in-game cash.</p>

  <h2>Where to look next</h2>
  <p>Our <a href="/cheats">GTA VI cheat code directory</a> separates reported inputs from entries whose controls and effects have been checked. If you have a first-hand demonstration or an official correction, <a href="/contact">send us the source</a> with the platform, game version, and steps needed to reproduce it. We will update this article when a claim can be verified. For the rules behind our labels, read the <a href="/editorial-standards">editorial standards</a>.</p>
</article>
</main>'''

html = html[:start] + article + html[end:]
html = html.replace(
    'The OpenWorld Atlas research status for alleged GTA VI money-cheat claims.',
    'GTA VI money cheat research: what is verified, what remains unconfirmed, and how to check a reported code safely.',
)
page.write_text(html, encoding="utf-8")
