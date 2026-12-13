import unittest

from scripts.portfolio import SITE, parse_portfolio

PAGE = """
<html lang="en"><head><meta charset="utf-8"></head><body>
<header>
  <h1>Denny Beus</h1>
  <p class="title-line">ML Engineer</p>
  <p class="bio">I build <strong>tools</strong> &amp; agents.</p>
  <ul class="links">
    <li><a href="https://github.com/me">GitHub</a></li>
    <li><a href="https://www.linkedin.com/in/me/">LinkedIn</a></li>
    <li><a href="https://t.me/me">Telegram</a></li>
  </ul>
</header>
<section aria-labelledby="products">
  <div class="card">
    <a class="card-name" href="https://t.me/me?text=Hello%20there">Setup</a>
    <p>Connect an agent.</p>
  </div>
</section>
<section aria-labelledby="projects">
  <div class="card">
    <a class="card-name" href="https://github.com/me/repo">repo</a><img src="stars">
    <p>Collect data.</p>
    <p class="card-more"><a href="/overview/">Overview</a></p>
  </div>
</section>
<ul class="xp-list"><li>School 21 <span class="xp-when">2026 to present</span></li></ul>
<ul><li class="tag">SQL</li><li class="tag">Python</li></ul>
<section aria-labelledby="newsletter">
  <h2>Beus Research</h2><a href="https://t.me/channel">Subscribe</a>
</section>
</body></html>
"""


class PortfolioTest(unittest.TestCase):
    def test_extracts_english_portfolio(self):
        data = parse_portfolio(PAGE)
        self.assertEqual(data["name"], "Denny Beus")
        self.assertEqual(data["title"], "ML Engineer")
        self.assertEqual(data["bio"], "I build tools & agents.")
        self.assertEqual(data["links"]["Website"], SITE)
        self.assertEqual(data["links"]["Beus Research"], "https://t.me/channel")
        self.assertEqual(data["skills"], ["SQL", "Python"])
        self.assertEqual(data["experience"], [{"name": "School 21", "dates": "2026 to present"}])
        self.assertEqual(data["services"][0]["url"], "https://t.me/me?text=Hello%20there")
        self.assertEqual(data["projects"], [
            {"name": "repo", "url": "https://github.com/me/repo", "description": "Collect data."}
        ])

    def test_rejects_empty_incomplete_and_localized_pages(self):
        for html in (
            "", PAGE[:-10], PAGE.replace('lang="en"', 'lang="ru"'),
            PAGE.replace("Telegram", "Other"),
            PAGE.replace("<p>Collect data.</p>", ""),
            PAGE.replace('class="tag"', 'class="skill"'),
            PAGE.replace("2026 to present", " "),
            PAGE.replace("Setup", ""),
        ):
            with self.subTest(html=html), self.assertRaises(ValueError):
                parse_portfolio(html)

    def test_rejects_untrusted_links(self):
        for url in ("", "javascript:void(0)", "http://t.me/name", "https://t.me@example.org/name"):
            with self.subTest(url=url), self.assertRaises(ValueError):
                parse_portfolio(PAGE.replace("https://t.me/channel", url))
