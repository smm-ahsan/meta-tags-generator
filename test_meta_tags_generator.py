#!/usr/bin/env python3
"""Unit tests for meta_tags_generator.py. Run: python3 -m unittest -v"""

import io
import json
import os
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout

import meta_tags_generator as mtg

GOOD_TITLE = "Best Social Media Marketing Services in Malta"  # 45 chars
GOOD_DESC = (
    "Grow your Malta business with social media marketing, content "
    "creation and SEO services from SMM Ahsan. Get a free demo today."
)  # 130 chars


class TestGenerateTags(unittest.TestCase):
    def test_title_and_description_tags(self):
        out = mtg.generate_tags(GOOD_TITLE, GOOD_DESC)
        self.assertIn(f"<title>{GOOD_TITLE}</title>", out)
        self.assertIn(f'<meta name="description" content="{GOOD_DESC}">', out)

    def test_open_graph_tags(self):
        out = mtg.generate_tags(
            GOOD_TITLE, GOOD_DESC, url="https://smmahsan.com/",
            image="https://smmahsan.com/og.jpg", site_name="SMM Ahsan",
            og_type="article", locale="en_GB",
        )
        self.assertIn('<meta property="og:title"', out)
        self.assertIn('<meta property="og:description"', out)
        self.assertIn('<meta property="og:type" content="article">', out)
        self.assertIn('<meta property="og:url" content="https://smmahsan.com/">', out)
        self.assertIn('<meta property="og:image" content="https://smmahsan.com/og.jpg">', out)
        self.assertIn('<meta property="og:site_name" content="SMM Ahsan">', out)
        self.assertIn('<meta property="og:locale" content="en_GB">', out)

    def test_twitter_card_with_and_without_image(self):
        with_image = mtg.generate_tags(GOOD_TITLE, image="https://x.test/i.jpg",
                                       twitter="smmahsan")
        self.assertIn('<meta name="twitter:card" content="summary_large_image">', with_image)
        self.assertIn('<meta name="twitter:site" content="@smmahsan">', with_image)
        self.assertIn('<meta name="twitter:image"', with_image)

        without = mtg.generate_tags(GOOD_TITLE)
        self.assertIn('<meta name="twitter:card" content="summary">', without)
        self.assertNotIn("twitter:image", without)
        self.assertNotIn("twitter:site", without)

    def test_canonical_and_robots(self):
        out = mtg.generate_tags(GOOD_TITLE, url="https://smmahsan.com/page",
                                robots="noindex, nofollow")
        self.assertIn('<link rel="canonical" href="https://smmahsan.com/page">', out)
        self.assertIn('<meta name="robots" content="noindex, nofollow">', out)

    def test_optional_tags_omitted_when_empty(self):
        out = mtg.generate_tags(GOOD_TITLE)
        self.assertNotIn('name="description"', out)
        self.assertNotIn("canonical", out)
        self.assertNotIn('name="robots"', out)
        self.assertNotIn("og:image", out)
        self.assertNotIn("og:site_name", out)

    def test_html_escaping(self):
        out = mtg.generate_tags('Fish & "Chips" <Malta>', "It's <great> & tasty")
        self.assertIn("<title>Fish &amp; &quot;Chips&quot; &lt;Malta&gt;</title>", out)
        self.assertIn("It&#x27;s &lt;great&gt; &amp; tasty", out)
        self.assertNotIn("<Malta>", out)

    def test_empty_title_raises(self):
        with self.assertRaises(ValueError):
            mtg.generate_tags("")
        with self.assertRaises(ValueError):
            mtg.generate_tags("   ")

    def test_defaults_website_and_en_us(self):
        out = mtg.generate_tags(GOOD_TITLE)
        self.assertIn('<meta property="og:type" content="website">', out)
        self.assertIn('<meta property="og:locale" content="en_US">', out)

    def test_twitter_handle_normalization(self):
        self.assertEqual(mtg.normalize_twitter_handle("smmahsan"), "@smmahsan")
        self.assertEqual(mtg.normalize_twitter_handle("@smmahsan"), "@smmahsan")
        self.assertEqual(mtg.normalize_twitter_handle(""), "")
        self.assertEqual(mtg.normalize_twitter_handle(None), "")


class TestLengthWarnings(unittest.TestCase):
    def test_good_lengths_no_warnings(self):
        self.assertEqual(mtg.length_warnings(GOOD_TITLE, GOOD_DESC), [])

    def test_short_title_warns(self):
        warnings = mtg.length_warnings("Short title", GOOD_DESC)
        self.assertEqual(len(warnings), 1)
        self.assertIn("title is 11 characters", warnings[0])

    def test_long_title_warns(self):
        warnings = mtg.length_warnings("T" * 61, GOOD_DESC)
        self.assertEqual(len(warnings), 1)
        self.assertIn("truncated", warnings[0])

    def test_short_and_long_description_warn(self):
        self.assertEqual(len(mtg.length_warnings(GOOD_TITLE, "Too short.")), 1)
        self.assertEqual(len(mtg.length_warnings(GOOD_TITLE, "D" * 161)), 1)

    def test_boundary_lengths_ok(self):
        self.assertEqual(mtg.length_warnings("T" * 30, "D" * 70), [])
        self.assertEqual(mtg.length_warnings("T" * 60, "D" * 160), [])


class TestConfigAndCli(unittest.TestCase):
    def _write_json(self, data):
        fd, path = tempfile.mkstemp(suffix=".json")
        with os.fdopen(fd, "w", encoding="utf-8") as fh:
            json.dump(data, fh)
        self.addCleanup(os.unlink, path)
        return path

    def test_load_config_rejects_unknown_keys(self):
        path = self._write_json({"title": GOOD_TITLE, "bogus": 1})
        with self.assertRaises(ValueError):
            mtg.load_config(path)

    def test_cli_direct_flags(self):
        stdout, stderr = io.StringIO(), io.StringIO()
        with redirect_stdout(stdout), redirect_stderr(stderr):
            rc = mtg.main(["--title", GOOD_TITLE, "--description", GOOD_DESC,
                           "--url", "https://smmahsan.com/"])
        self.assertEqual(rc, 0)
        self.assertIn("<title>", stdout.getvalue())
        self.assertEqual(stderr.getvalue(), "")

    def test_cli_json_mode_and_flag_override(self):
        path = self._write_json({"title": GOOD_TITLE, "site_name": "SMM Ahsan"})
        stdout = io.StringIO()
        with redirect_stdout(stdout), redirect_stderr(io.StringIO()):
            rc = mtg.main(["--json", path, "--site-name", "Override Name"])
        self.assertEqual(rc, 0)
        self.assertIn('content="Override Name"', stdout.getvalue())

    def test_cli_warns_on_stderr_for_short_title(self):
        stdout, stderr = io.StringIO(), io.StringIO()
        with redirect_stdout(stdout), redirect_stderr(stderr):
            mtg.main(["--title", "Tiny"])
        self.assertIn("Warning: title is 4 characters", stderr.getvalue())
        self.assertIn("<title>Tiny</title>", stdout.getvalue())

    def test_cli_output_file(self):
        fd, out_path = tempfile.mkstemp(suffix=".html")
        os.close(fd)
        self.addCleanup(os.unlink, out_path)
        with redirect_stdout(io.StringIO()), redirect_stderr(io.StringIO()):
            rc = mtg.main(["--title", GOOD_TITLE, "--output", out_path])
        self.assertEqual(rc, 0)
        with open(out_path, encoding="utf-8") as fh:
            self.assertIn(f"<title>{GOOD_TITLE}</title>", fh.read())

    def test_cli_missing_title_exits(self):
        with redirect_stderr(io.StringIO()):
            with self.assertRaises(SystemExit):
                mtg.main([])


if __name__ == "__main__":
    unittest.main()
