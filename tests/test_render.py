import json
import re
import unittest
from xml.etree import ElementTree

from scripts.portfolio import parse_portfolio
from scripts.render import FILES, render
from test_portfolio import PAGE


class ProfileTest(unittest.TestCase):
    def setUp(self):
        self.profile = parse_portfolio(PAGE)

    def test_tab_destinations_and_assets(self):
        text, assets = render(self.profile)
        self.assertEqual(text.count('<details name="profile-files">'), len(FILES))
        for key, extension, *_ in FILES:
            self.assertIn(f'href="#user-content-{key}"', text)
            self.assertIn(f'alt="{key}.{extension}"', text)
            self.assertEqual(text.count(f'<a id="{key}"></a>'), 1)
        self.assertEqual(set(re.findall(r'\./assets/([^"]+)', text)), set(assets))
        for name, svg in assets.items():
            ElementTree.fromstring(svg)
            if name.startswith("about"):
                self.assertIn("prefers-reduced-motion", svg)
                self.assertNotIn("infinite", svg)

    def test_sync_includes_new_technologies_and_escapes_text(self):
        self.profile["skills"].append("DuckDB")
        self.profile["projects"][0]["name"] = "Read <&> write"
        self.profile["name"] = 'A & B'
        text, assets = render(self.profile)
        self.assertIn("Read &lt;&amp;&gt; write", text)
        self.assertIn('href="https://github.com/me/repo"', text)
        self.assertIn('href="https://t.me/me?text=Hello%20there"', text)
        self.assertIn("A &amp; B", assets["about.svg"])
        groups = json.loads(text.split("```json\n")[1].split("```")[0])
        self.assertCountEqual(sum(groups.values(), []), self.profile["skills"])
        self.assertEqual(render(self.profile), (text, assets))
