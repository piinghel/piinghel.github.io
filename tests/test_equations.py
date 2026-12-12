"""Each article must contain all the glyphs it uses, without a math font."""

import json
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path


class EquationTests(unittest.TestCase):
    def test_self_contained_equations(self):
        path = Path(__file__).resolve().parents[1] / "_data/equations.json"
        equations = json.loads(path.read_text())
        self.assertTrue(equations)
        for url, article in equations.items():
            glyphs = ET.fromstring(article["glyphs"])
            defined = {"#" + glyph.attrib["id"] for glyph in glyphs.findall("path")}
            used = set()
            for tex, markup in article["formulas"].items():
                with self.subTest(url=url, tex=tex):
                    root = ET.fromstring(markup)
                    self.assertIsNotNone(root.find("./{*}svg[@aria-hidden='true']"))
                    self.assertIsNotNone(root.find("./span/{*}math"))
                    self.assertIsNone(root.find(".//{*}merror"))
                    self.assertIsNone(root.find(".//{*}text"))
                    references = root.findall("./{*}svg//{*}use")
                    self.assertTrue(references)
                    for glyph in references:
                        used.add(glyph.attrib["{http://www.w3.org/1999/xlink}href"])
            self.assertEqual(used, defined, url)
