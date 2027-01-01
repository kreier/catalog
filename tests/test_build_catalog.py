"""Unit tests for scripts/build_catalog.py (stdlib unittest)."""

from __future__ import annotations

import sys
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))

import build_catalog as bc


class BuildCatalogTests(unittest.TestCase):
    def test_normalize_utc_iso(self) -> None:
        self.assertEqual(bc.normalize_utc_iso("2027-01-01T04:18:14Z"), "2027-01-01T04:18:14Z")
        self.assertEqual(
            bc.normalize_utc_iso("2027-01-01T04:18:14.781453+00:00"),
            "2027-01-01T04:18:14Z",
        )
        self.assertEqual(
            bc.normalize_utc_iso("2027-01-01T11:00:00+07:00"),
            "2027-01-01T04:00:00Z",
        )
        self.assertIsNone(bc.normalize_utc_iso(None))
        self.assertIsNone(bc.normalize_utc_iso("not-a-date"))

    def test_linked_page(self) -> None:
        header = (
            '<https://api.github.com/repos/o/r/commits?page=2>; rel="next", '
            '<https://api.github.com/repos/o/r/commits?page=42>; rel="last"'
        )
        self.assertEqual(bc.linked_page(header, "next"), "https://api.github.com/repos/o/r/commits?page=2")
        self.assertEqual(bc.linked_page(header, "last"), "https://api.github.com/repos/o/r/commits?page=42")
        self.assertIsNone(bc.linked_page(header, "prev"))

    def test_compute_streaks(self) -> None:
        days = {
            "2026-12-26": 1,
            "2026-12-27": 2,
            "2026-12-28": 0,
            "2026-12-29": 3,
            "2026-12-30": 1,
            "2026-12-31": 4,
            "2027-01-01": 0,  # today has 0 so far; streak through yesterday still counts
            "2027-01-02": 9,  # future date ignored
        }
        longest, current = bc.compute_streaks(days, "2027-01-01")
        self.assertEqual(longest, 3)
        self.assertEqual(current, 3)
        self.assertEqual(bc.compute_streaks({}, "2027-01-01"), (0, 0))

    def test_compute_top_languages_excludes_forks_and_named(self) -> None:
        repos = [
            {
                "name": "my-python-app",
                "fork": False,
                "primary_language": "Python",
                "languages": [{"name": "Python", "bytes": 600, "loc": 30}],
            },
            {
                "name": "my-web-app",
                "fork": False,
                "primary_language": "TypeScript",
                "languages": [{"name": "TypeScript", "bytes": 400, "loc": 20}],
            },
            {
                "name": "jetson_nano_overclock",
                "fork": True,
                "primary_language": "C",
                "languages": [{"name": "C", "bytes": 759_000_000, "loc": 22_000_000}],
            },
            {
                "name": "vendored-dump",
                "fork": False,
                "primary_language": "C",
                "languages": [{"name": "C", "bytes": 500_000, "loc": 10_000}],
            },
            {
                "name": "tiny-go-tool",
                "fork": False,
                "primary_language": "Go",
                "languages": [],
            },
        ]
        original = bc.compute_top_languages(
            repos, limit=5, exclude_forks=True, excluded_names={"vendored-dump"}
        )
        self.assertEqual([x["name"] for x in original], ["Python", "TypeScript", "Go"])
        self.assertEqual(original[0]["percent"], 60.0)
        self.assertEqual(original[1]["percent"], 40.0)
        self.assertIsNone(original[2]["bytes"])

        all_pub = bc.compute_top_languages(repos, limit=5, exclude_forks=False)
        self.assertEqual(all_pub[0]["name"], "C")

    def test_fetch_public_repos_filters_private(self) -> None:
        fake_page = [
            {"name": "public-one", "private": False},
            {"name": "secret-one", "private": True},
        ]
        with mock.patch.object(bc, "http_request_json", return_value=(fake_page, {})):
            repos = bc.fetch_public_repos("kreier", "dummy-token")
        self.assertEqual([r["name"] for r in repos], ["public-one"])

    def test_build_history_payload_upsert_and_sort(self) -> None:
        prev = {
            "snapshots": [
                {
                    "month": "2026-12",
                    "generated_at": "2026-12-02T04:27:00Z",
                    "total_accounts": 12,
                    "accounts_with_catalog_api_v1": 1,
                    "total_public_repositories": 290,
                    "total_commits_default_branch": 75000,
                    "total_size_kb": 5000000,
                    "total_contributions_all_years": 10500,
                    "kreier_public_repositories": 244,
                    "kreier_commits": 73000,
                    "kreier_contributions": 9800,
                }
            ]
        }
        cat = {
            "account": {"login": "kreier"},
            "summary": {
                "public_repositories": 246,
                "total_commits_default_branch": 73767,
                "contributions_all_years": 9848,
            },
        }
        acc = {
            "summary": {
                "total_accounts": 13,
                "accounts_with_catalog_api_v1": 10,
                "total_public_repositories": 313,
                "total_commits_default_branch": 78014,
                "total_size_kb": 5399438,
                "total_contributions_all_years": 11029,
            }
        }
        hist = bc.build_history_payload(prev, cat, acc, generated_at="2027-01-01T15:00:00Z")
        self.assertEqual([s["month"] for s in hist["snapshots"]], ["2026-12", "2027-01"])
        hist2 = bc.build_history_payload(hist, cat, acc, generated_at="2027-01-02T04:27:00Z")
        self.assertEqual(len(hist2["snapshots"]), 2)
        self.assertEqual(hist2["snapshots"][-1]["generated_at"], "2027-01-02T04:27:00Z")

    def test_discover_earliest_contribution_year(self) -> None:
        fake_response = {
            "data": {
                "user": {
                    "y2010": {"contributionCalendar": {"totalContributions": 0}},
                    "y2011": {"contributionCalendar": {"totalContributions": 9}},
                    "y2017": {"contributionCalendar": {"totalContributions": 0}},
                }
            }
        }
        with mock.patch.object(bc, "http_request_json", return_value=(fake_response, {})):
            self.assertEqual(bc.discover_earliest_contribution_year("kreier", 2018, "tok"), 2011)

        empty_response = {"data": {"user": {"y2011": {"contributionCalendar": {"totalContributions": 0}}}}}
        with mock.patch.object(bc, "http_request_json", return_value=(empty_response, {})):
            self.assertEqual(bc.discover_earliest_contribution_year("kreier", 2018, "tok"), 2018)

        self.assertEqual(bc.discover_earliest_contribution_year("old", 2008, "tok"), 2008)


if __name__ == "__main__":
    unittest.main()
