"""Проверка сравнения версий и ссылок обратной связи."""

import sys
import unittest
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from tropa import APP_VERSION, REPO_URL  # noqa: E402
from tropa.updates import (  # noqa: E402
    bug_url,
    idea_url,
    installer_asset_url,
    is_newer,
    parse_version,
    release_page,
)


class UpdateTests(unittest.TestCase):
    def test_versions(self):
        self.assertEqual(parse_version("v1.10.2"), (1, 10, 2))
        self.assertTrue(is_newer("1.10.0", "1.9.9"))
        self.assertFalse(is_newer("1.1.0", "1.1.0"))
        self.assertFalse(is_newer("garbage", "1.0.0"))

    def test_feedback_links(self):
        idea = urlsplit(idea_url())
        self.assertTrue(idea_url().startswith(REPO_URL + "/issues/new?"))
        self.assertEqual(parse_qs(idea.query), {"template": ["idea.yml"], "version": [APP_VERSION]})
        bug = parse_qs(urlsplit(bug_url("26.10.21")).query)
        self.assertEqual(bug["template"], ["bug.yml"])
        self.assertEqual(bug["core"], ["26.10.21"])
        self.assertIn("os", bug)
        self.assertEqual(release_page("1.3.1"), REPO_URL + "/releases/latest")
        self.assertEqual(release_page(), REPO_URL + "/releases/latest")

    def test_installer_asset_uses_latest_release_assets(self):
        payload = {
            "assets": [
                {"name": "checksums.txt", "browser_download_url": "https://example/checksums.txt"},
                {"name": "Tropa-Setup-1.3.1.exe", "browser_download_url": "https://github.com/rafil050/tropa/releases/download/v1.3.1/Tropa-Setup-1.3.1.exe"},
            ]
        }
        self.assertEqual(
            installer_asset_url(payload),
            "https://github.com/rafil050/tropa/releases/download/v1.3.1/Tropa-Setup-1.3.1.exe",
        )

    def test_installer_asset_falls_back_to_latest_page(self):
        self.assertEqual(installer_asset_url({"assets": []}), REPO_URL + "/releases/latest")


if __name__ == "__main__":
    unittest.main()
