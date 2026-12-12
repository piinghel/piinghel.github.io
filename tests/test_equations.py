"""Static equations must be usable without JavaScript or a math font."""

import json
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path


class EquationTests(unittest.TestCase):
    def test_self_contained_equations(self):
        path = Path(__file__).resolve().parents[1] / "_data/equations.json"
        equations = json.loads(path.read_text())
        self.assertTrue(equations)
        for url, formulas in equations.items():
            for tex, markup in formulas.items():
                with self.subTest(url=url, tex=tex):
                    root = ET.fromstring(markup)
                    self.assertIsNotNone(root.find("./{*}svg//{*}path"))
                    self.assertIsNotNone(root.find("./span/{*}math"))
                    self.assertIsNone(root.find(".//{*}merror"))
                    self.assertIsNone(root.find(".//{*}use"))
                    self.assertIsNone(root.find(".//{*}text"))
