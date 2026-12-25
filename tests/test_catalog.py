import copy
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import catalog


class CatalogTests(unittest.TestCase):
    def setUp(self):
        self.data = catalog.load()
        self.first = self.data["sources"][0]

    def test_the_catalog_has_no_problems(self):
        self.assertEqual(catalog.problems(self.data), [])

    def test_the_page_matches_the_data(self):
        page = catalog.PAGE.read_text(encoding="utf-8")
        self.assertEqual(page, catalog.render(self.data), "run: python catalog.py render")

    def test_every_source_is_on_the_page(self):
        page = catalog.render(self.data)
        for source in self.data["sources"]:
            self.assertIn(f"[{source['name']}]({source['docs']})", page)

    def test_mistakes_are_reported(self):
        cases = {
            "listed twice": lambda d: d["sources"].append(copy.deepcopy(d["sources"][0])),
            "docs is not": lambda d: d["sources"][0].update(docs="http://example.com"),
            "open_url is not": lambda d: d["sources"][0].update(open_url="https://user:pw@example.com"),
            "role must be": lambda d: d["sources"][0].update(role="best"),
            "holds is empty": lambda d: d["sources"][0].update(holds=" "),
            "unknown fields": lambda d: d["sources"][0].update(score=5),
            "not a date": lambda d: d["sources"][0]["checked"].update(on="yesterday"),
            "has no sources": lambda d: d.update(sources=[]),
        }
        for expected, spoil in cases.items():
            with self.subTest(expected):
                broken = copy.deepcopy(self.data)
                spoil(broken)
                self.assertIn(expected, "\n".join(catalog.problems(broken)))

    def test_an_open_address_needs_a_check_result(self):
        broken = copy.deepcopy(self.data)
        source = next(s for s in broken["sources"] if s["open_url"])
        source["checked"]["open_url"] = None
        self.assertIn("do not match", "\n".join(catalog.problems(broken)))

    def test_check_records_results_and_names_failures(self):
        down = self.first["docs"]
        failed = catalog.check(
            self.data, "2030-01-02",
            get=lambda url: None if url is None else (404 if url == down else 200),
        )
        self.assertIn(f"{self.first['id']}: docs answered 404", failed)
        self.assertEqual(self.first["checked"]["on"], "2030-01-02")
        self.assertEqual(self.first["checked"]["docs"], 404)
        self.assertEqual(catalog.problems(self.data), [])

    def test_a_source_that_did_not_answer_is_not_shown_as_open(self):
        source = next(s for s in self.data["sources"] if s["open_url"])
        source["checked"]["open_url"] = 503
        self.assertFalse(catalog.is_open(source))
        self.assertIn("No answer (503)", catalog.render(self.data))


if __name__ == "__main__":
    unittest.main()
