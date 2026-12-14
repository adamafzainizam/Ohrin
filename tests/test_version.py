import re
import unittest
from pathlib import Path

import ohrin

ROOT = Path(__file__).resolve().parent.parent


class VersionTests(unittest.TestCase):
    def test_version_is_semver(self):
        self.assertRegex(ohrin.__version__, r"^\d+\.\d+\.\d+$")

    def test_changelog_top_release_matches_version(self):
        text = (ROOT / "CHANGELOG.md").read_text(encoding="utf-8")
        releases = re.findall(r"(?m)^## \[(\d+\.\d+\.\d+)\]", text)
        self.assertTrue(releases, "CHANGELOG.md has no released version heading")
        self.assertEqual(releases[0], ohrin.__version__)

    def test_changelog_keeps_an_unreleased_section_above_releases(self):
        text = (ROOT / "CHANGELOG.md").read_text(encoding="utf-8")
        unreleased = text.find("## [Unreleased]")
        first_release = re.search(r"(?m)^## \[\d", text)
        self.assertNotEqual(unreleased, -1)
        self.assertLess(unreleased, first_release.start())

    def test_release_notes_exist_for_version(self):
        notes = ROOT / "docs" / "releases" / f"v{ohrin.__version__}.md"
        self.assertTrue(notes.is_file(), notes)

    def test_docs_match_the_published_head(self):
        notes = f"docs/releases/v{ohrin.__version__}.md"
        for name in ("README.md", "THIRD_PARTY_NOTICES.md", notes):
            text = (ROOT / name).read_text(encoding="utf-8").lower()
            self.assertNotRegex(text, r"no (trained )?(instrument )?(head|model) is published", name)
            self.assertNotIn("no trained instrument head is published", text, name)
            self.assertNotIn("no trained head is published", text, name)
        for name in ("THIRD_PARTY_NOTICES.md", notes):
            text = (ROOT / name).read_text(encoding="utf-8")
            self.assertIn("CC BY 4.0", text, name)
            self.assertIn("Humphrey, Eric J., Durand, Simon, and McFee, Brian", text, name)


if __name__ == "__main__":
    unittest.main()
