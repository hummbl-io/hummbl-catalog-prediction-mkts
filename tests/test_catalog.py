import contextlib
import copy
import http.client
import io
import json
import sys
import tempfile
import unittest
import urllib.error
from pathlib import Path
from unittest import mock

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
            "not an object": lambda d: d["sources"].append("a string"),
            "holds is empty": lambda d: d["sources"][0].update(holds=" "),
            "unknown fields": lambda d: d["sources"][0].update(score=5),
            "not a date": lambda d: d["sources"][0]["checked"].update(on="yesterday"),
            "has no sources": lambda d: d.update(sources=[]),
            "title is empty": lambda d: d.update(title=""),
            "title has a line break": lambda d: d.update(title="Markets\n"),
            "root fields": lambda d: d.update(extra=1),
            "id is empty": lambda d: d["sources"][0].update(id=""),
            "holds has a line break": lambda d: d["sources"][0].update(holds="one\ntwo"),
            "name has a line break": lambda d: d["sources"][0].update(name="one\n"),
            "id has a line break": lambda d: d["sources"][0].update(id="one\r\n"),
            "checked.docs must be": lambda d: d["sources"][0]["checked"].update(docs="200"),
            "checked.open_url must be": lambda d: next(s for s in d["sources"] if s["open_url"])["checked"].update(open_url="200"),
        }
        for expected, spoil in cases.items():
            with self.subTest(expected):
                broken = copy.deepcopy(self.data)
                spoil(broken)
                self.assertIn(expected, "\n".join(catalog.problems(broken)))

    def test_only_plain_dates_are_accepted(self):
        for on in ("20261225", "2026-W52-5", "2026-13-01", "2026-12-25\n", None, 20261225):
            with self.subTest(on):
                self.first["checked"]["on"] = on
                self.assertIn("not a date", "\n".join(catalog.problems(self.data)))

    def test_a_catalog_that_is_not_an_object_is_reported_not_raised(self):
        for data in ([], None, "text", 5):
            with self.subTest(data):
                self.assertEqual(catalog.problems(data), ["the catalog is not an object"])

    def test_malformed_addresses_are_reported_not_raised(self):
        for url in ("https://[::1", "https://example.com:port/", "https://", "https://example.com/\n", "https://example.com/a b", None, 5):
            with self.subTest(url):
                self.first["docs"] = url
                self.assertIn("docs is not", "\n".join(catalog.problems(self.data)))

    def test_a_broken_reply_counts_as_unreachable(self):
        for error in (http.client.BadStatusLine("x"), OSError("down")):
            with self.subTest(error), mock.patch("urllib.request.urlopen", side_effect=error):
                self.assertEqual(catalog.status("https://example.com/"), 0)

    def test_a_number_that_is_not_an_http_status_counts_as_no_answer(self):
        odd = urllib.error.HTTPError("https://example.com/", 600, "Probe", {}, None)
        with mock.patch("urllib.request.urlopen", side_effect=odd):
            self.assertEqual(catalog.status("https://example.com/"), 0)

    def run_check(self, data, answer):
        """Run `check` on a copy, with every request answered by `answer`."""
        with tempfile.TemporaryDirectory() as folder:
            sources, page = Path(folder) / "sources.json", Path(folder) / "catalog.md"
            sources.write_text(json.dumps(data), encoding="utf-8")
            real, out = catalog.check, io.StringIO()
            asked = mock.Mock(side_effect=lambda url: None if url is None else answer)
            with (
                mock.patch.object(catalog, "PAGE", page),
                mock.patch.object(catalog, "load", lambda: json.loads(sources.read_text(encoding="utf-8"))),
                mock.patch.object(catalog, "SOURCES", sources),
                mock.patch.object(catalog, "check", lambda c, today: real(c, today, get=asked)),
                contextlib.redirect_stdout(out),
            ):
                code = catalog.main(["check"])
            return code, out.getvalue(), json.loads(sources.read_text(encoding="utf-8")), asked.called

    def test_unreachable_sources_are_named_and_saved(self):
        for answer in (0, 202):
            with self.subTest(answer):
                code, said, saved, _ = self.run_check(self.data, answer)
                self.assertEqual(code, 1)
                self.assertIn(f"{self.first['id']}: docs answered {answer}", said)
                self.assertEqual(saved["sources"][0]["checked"]["docs"], answer)

    def test_check_repairs_old_results_but_stops_on_other_mistakes(self):
        for old in ({}, None):
            self.first["checked"] = old
            self.assertEqual(self.run_check(self.data, 200)[0], 0)
        del self.first["checked"]  # what the README tells people to write
        self.assertEqual(self.run_check(self.data, 200)[0], 0)
        self.first["docs"] = "http://example.com"
        code, said, _, asked = self.run_check(self.data, 200)
        self.assertEqual((code, asked), (1, False))
        self.assertIn("docs is not", said)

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

    def test_a_changed_address_needs_a_new_check(self):
        for field in ("docs", "open_url"):
            with self.subTest(field):
                data = copy.deepcopy(self.data)
                source = next(s for s in data["sources"] if s["open_url"])
                source[field] = "https://example.com/replaced"
                self.assertIn("address changed", "\n".join(catalog.problems(data)))

    def test_a_list_as_a_role_is_reported_not_raised(self):
        self.first["role"] = ["authority"]
        self.assertIn("role must be", "\n".join(catalog.problems(self.data)))

    def test_a_source_that_did_not_answer_is_not_shown_as_open(self):
        source = next(s for s in self.data["sources"] if s["open_url"])
        source["checked"]["open_url"] = 503
        self.assertFalse(catalog.is_open(source))
        self.assertIn("Did not work (503)", catalog.render(self.data))
        source["checked"]["open_url"] = 0
        self.assertIn("| No answer |", catalog.render(self.data))


if __name__ == "__main__":
    unittest.main()
