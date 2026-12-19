import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import audit  # noqa: E402

SERVICES = ["Window cleaning", "Gutter cleaning", "Pressure washing"]
AREAS = ["Port Alder", "Fenmore", "Dunsby"]


def run(folder, services=(), areas=()):
    res = audit.audit(audit.Fetcher("https://example.com", folder), services, areas)
    return {r["id"]: r["status"] for r in res}


def site(files):
    d = tempfile.mkdtemp()
    for name, body in files.items():
        (Path(d) / name).write_text(body, encoding="utf-8")
    return d


class Examples(unittest.TestCase):
    def test_broken_fails_the_big_ones(self):
        r = run(ROOT / "examples/broken", SERVICES, AREAS)
        for k in ("phone_text", "one_phone", "business_data", "buy_or_book_path", "services_listed", "area_listed"):
            self.assertEqual(r[k], "fail", k)

    def test_fixed_passes_everything(self):
        r = run(ROOT / "examples/fixed", SERVICES, AREAS)
        self.assertEqual([k for k, v in r.items() if v != "pass"], [])

    def test_exit_code(self):
        self.assertEqual(audit.main(["--dir", str(ROOT / "examples/broken")]), 1)
        self.assertEqual(audit.main(["--dir", str(ROOT / "examples/fixed")]), 0)


class Robots(unittest.TestCase):
    def test_star_block_hits_all_assistants(self):
        self.assertIn("GPTBot", audit.blocked_bots("User-agent: *\nDisallow: /\n"))

    def test_specific_allow_beats_star_block(self):
        b = audit.blocked_bots("User-agent: *\nDisallow: /\n\nUser-agent: GPTBot\nAllow: /\n")
        self.assertNotIn("GPTBot", b)
        self.assertIn("ClaudeBot", b)

    def test_training_opt_out_is_not_a_problem(self):
        self.assertEqual(audit.blocked_bots("User-agent: Google-Extended\nDisallow: /\n"), [])

    def test_partial_disallow_is_fine(self):
        self.assertEqual(audit.blocked_bots("User-agent: *\nDisallow: /admin\n"), [])


class Pages(unittest.TestCase):
    def test_image_only_phone_fails_and_noindex_fails(self):
        d = site({"index.html": '<html><head><meta name="robots" content="noindex"></head><body><img src="p.png"></body></html>'})
        r = run(d)
        self.assertEqual(r["phone_text"], "fail")
        self.assertEqual(r["not_noindex"], "fail")

    def test_graph_jsonld_and_phone_mismatch(self):
        ld = ('{"@context":"https://schema.org","@graph":[{"@type":"Plumber","name":"A","telephone":"+1-206-555-0100",'
              '"address":{"@type":"PostalAddress","streetAddress":"1 Main"}}]}')
        page = f'<html><head><title>A</title><script type="application/ld+json">{ld}</script></head><body>Call (206) 555-0199</body></html>'
        r = run(site({"index.html": page}))
        self.assertEqual(r["business_data"], "pass")
        self.assertEqual(r["data_matches_page"], "fail")

    def test_captcha_on_path_is_flagged(self):
        page = '<html><body><script src="https://www.google.com/recaptcha/api.js"></script><form></form></body></html>'
        self.assertEqual(run(site({"index.html": page}))["no_captcha_on_path"], "fail")

    def test_terminal_escapes_in_site_text_are_stripped(self):
        page = '<html><head><title>x</title><meta name="description" content="hi \x1b[31mRED\x07"></head><body>a</body></html>'
        res = audit.audit(audit.Fetcher("https://example.com", site({"index.html": page})))
        ev = next(r["evidence"] for r in res if r["id"] == "description")
        self.assertNotIn("\x1b", ev)
        self.assertNotIn("\x07", ev)

    def test_html_served_as_llms_txt_does_not_count(self):
        d = site({"index.html": "<html><body>hi</body></html>"})
        self.assertEqual(run(d)["llms_txt"], "fail")


if __name__ == "__main__":
    unittest.main()
