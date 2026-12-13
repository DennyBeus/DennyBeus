import ast
import json
import re
import unittest
from xml.etree import ElementTree

from scripts.documents import documents
from scripts.editor import CONTACTS, FILES
from scripts.portfolio import parse_portfolio
from scripts.render import render
from test_portfolio import PAGE


class ProfileTest(unittest.TestCase):
    def setUp(self):
        self.profile = parse_portfolio(PAGE)

    def test_tab_destinations_and_assets(self):
        text, assets = render(self.profile)
        self.assertNotIn("<details", text)
        self.assertNotIn("<summary", text)
        self.assertEqual(text.count("<pre>"), 1)
        for key, name, *_ in FILES:
            self.assertIn(f'href="#user-content-{key}"', text)
            self.assertIn(f'alt="{name}"', text)
            self.assertEqual(text.count(f'id="{key}"'), 1)
        for label, *_ in CONTACTS:
            self.assertIn(f'href="{self.profile["links"][label]}"', text)
        self.assertEqual(set(re.findall(r'\./assets/([^"]+)', text)), set(assets))
        for svg in assets.values():
            ElementTree.fromstring(svg)
            self.assertNotRegex(svg, r"@keyframes|<animate|animation:|<script")

    def test_all_files_share_one_grid_and_font_size(self):
        _, assets = render(self.profile)
        self.assertEqual(sum(f[3] for f in FILES), 80)
        self.assertEqual(sum(f[2] for f in CONTACTS), 80)
        for prefix, width, height in [("", 960, 440), ("narrow/", 480, 600)]:
            def size(key):
                svg = ElementTree.fromstring(assets[prefix + key + ".svg"])
                self.assertEqual(svg[1].get("font-size"), "20")
                return int(svg.get("width")), int(svg.get("height"))

            for key, _, _, cells, _ in FILES:
                for suffix in ("", "-active"):
                    self.assertEqual(size(f"tab-{key}{suffix}"), (width * cells / 80, 40))
                total = size("title")[1] + 40
                for part in range(5):
                    if key == "about" and part == 3:
                        sizes = [size(f"contact-{i}") for i in range(len(CONTACTS))]
                        self.assertEqual(sum(w for w, _ in sizes), width)
                        self.assertEqual({h for _, h in sizes}, {40})
                        total += 40
                    else:
                        w, h = size(f"{key}-{part}")
                        self.assertEqual(w, width)
                        total += h
                self.assertEqual(total, height)

    def test_sync_includes_new_technologies_and_escapes_text(self):
        self.profile["skills"].append("DuckDB")
        self.profile["projects"][0]["name"] = "Read <&> write"
        self.profile["name"] = "A & B"
        text, assets = render(self.profile)
        self.assertIn('href="https://github.com/me/repo"', text)
        self.assertIn('href="https://t.me/me?text=Hello%20there"', text)
        self.assertIn("A &amp; B", assets["about-0.svg"])
        for compact in (True, False):
            files = documents(self.profile, compact)
            ast.parse("\n".join(files["projects"]))
            groups = json.loads("\n".join(files["skills"]))
            self.assertCountEqual(sum(groups.values(), []), self.profile["skills"])
        self.assertEqual(render(self.profile), (text, assets))

    def test_extra_projects_and_long_descriptions_keep_the_fixed_grid(self):
        self.profile["projects"] *= 5
        self.profile["projects"][0]["description"] = "Long description " * 20
        for compact, rows in [(False, 12), (True, 20)]:
            lines = documents(self.profile, compact)["projects"]
            self.assertEqual(len(lines), rows)
            self.assertEqual(len(ast.parse("\n".join(lines)).body), 4)

    def test_invalid_layout_fails_before_publication(self):
        self.profile["name"] = "Long name " * 10
        with self.assertRaises(ValueError):
            render(self.profile)
