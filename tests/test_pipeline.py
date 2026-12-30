# -*- coding: utf-8 -*-
"""Automated tests for the OpenSourceAid data pipeline (stdlib unittest only).

Tests that exercise ``scripts/`` never touch the real working tree: each test
copies the repository into a temporary directory and runs the scripts there
with ``subprocess``.  The repository-invariant tests at the bottom are
read-only checks against the real files.
"""
from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent

SCRIPT_TIMEOUT = 60


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _ignore_for_copy(directory, names):
    ignored = {".git", "__pycache__", ".pytest_cache", ".mypy_cache"}
    return [n for n in names if n in ignored]


def copy_repo(tmpdir: str) -> Path:
    """Copy the repository (minus VCS/cache dirs) into ``tmpdir``."""
    dst = Path(tmpdir) / "repo"
    shutil.copytree(REPO_ROOT, dst, ignore=_ignore_for_copy)
    return dst


def run_script(repo: Path, script: str, *args: str) -> subprocess.CompletedProcess:
    env = dict(os.environ)
    env["PYTHONUTF8"] = "1"
    env["PYTHONIOENCODING"] = "utf-8"
    env["PYTHONDONTWRITEBYTECODE"] = "1"
    return subprocess.run(
        [sys.executable, str(repo / "scripts" / script), *args],
        cwd=str(repo),
        env=env,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        timeout=SCRIPT_TIMEOUT,
    )


def proc_output(proc: subprocess.CompletedProcess) -> str:
    return (proc.stdout or "") + "\n" + (proc.stderr or "")


def read_json(path: Path):
    with open(path, "r", encoding="utf-8-sig") as f:
        return json.load(f)


def write_json(path: Path, data) -> None:
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
        f.write("\n")


def make_record(
    rid: str = "rec-1",
    contributor: str = "alice",
    co=None,
    kind: str = "pr",
    repo: str = "owner/project",
    url: str = "https://github.com/owner/project/pull/1",
    status: str = "merged",
    date: str = "2026-12-30",
    summary: str = "Fix a bug in the project.",
) -> dict:
    rec = {
        "id": rid,
        "contributor": contributor,
        "kind": kind,
        "repo": repo,
        "url": url,
        "date": date,
        "summary": summary,
    }
    if co is not None:
        rec["co_contributors"] = list(co)
    if status is not None:
        rec["status"] = status
    return rec


class RepoCopyTestCase(unittest.TestCase):
    """Base class providing a fresh throwaway copy of the repository."""

    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.repo = copy_repo(self._tmp.name)

    def write_records(self, records, volunteers=None) -> None:
        write_json(self.repo / "data" / "contributions.json", {"version": 1, "records": records})
        if volunteers is not None:
            write_json(self.repo / "data" / "volunteers.json", {"version": 1, "volunteers": volunteers})

    def build(self, records, volunteers=None) -> dict:
        self.write_records(records, volunteers)
        proc = run_script(self.repo, "build.py")
        self.assertEqual(proc.returncode, 0, proc_output(proc))
        return read_json(self.repo / "docs" / "data.json")


# ---------------------------------------------------------------------------
# validate.py
# ---------------------------------------------------------------------------

class ValidateTests(RepoCopyTestCase):
    def test_current_data_validates(self):
        proc = run_script(self.repo, "validate.py")
        self.assertEqual(proc.returncode, 0, proc_output(proc))
        self.assertIn("OK:", proc.stdout)

    def test_valid_synthetic_record_passes(self):
        self.write_records([make_record(co=["bob"])])
        proc = run_script(self.repo, "validate.py")
        self.assertEqual(proc.returncode, 0, proc_output(proc))
        self.assertIn("OK: 1 contribution record(s)", proc.stdout)

    def _assert_invalid(self, records, expected_fragment, version=1):
        write_json(
            self.repo / "data" / "contributions.json",
            {"version": version, "records": records},
        )
        proc = run_script(self.repo, "validate.py")
        output = proc_output(proc)
        self.assertNotEqual(proc.returncode, 0, f"validation unexpectedly passed:\n{output}")
        self.assertIn(expected_fragment, output)

    def test_rejects_invalid_records(self):
        not_list_co = make_record(rid="bad-co-type")
        not_list_co["co_contributors"] = "bob"

        cases = [
            ("bad_url_http", [make_record(rid="r1", url="http://github.com/owner/project/pull/1")], "invalid url"),
            ("bad_url_text", [make_record(rid="r1", url="not-a-url")], "invalid url"),
            ("bad_date_format", [make_record(rid="r1", date="2026/12/30")], "invalid date"),
            ("bad_date_calendar", [make_record(rid="r1", date="2026-02-30")], "invalid calendar date"),
            ("bad_kind", [make_record(rid="r1", kind="feature")], "invalid kind"),
            ("bad_contributor_at", [make_record(rid="r1", contributor="@alice")], "invalid contributor"),
            ("bad_contributor_space", [make_record(rid="r1", contributor="alice smith")], "invalid contributor"),
            ("bad_contributor_empty", [make_record(rid="r1", contributor="")], "invalid contributor"),
            ("bad_co_contributor", [make_record(rid="r1", co=["not valid"])], "invalid co-contributor login"),
            ("co_repeats_main", [make_record(rid="r1", contributor="alice", co=["Alice"])], "repeats the main contributor"),
            ("co_not_list", [not_list_co], "'co_contributors' must be a list"),
            ("bad_repo_no_slash", [make_record(rid="r1", repo="owner")], "invalid repo"),
            ("bad_repo_extra_slash", [make_record(rid="r1", repo="owner/project/extra")], "invalid repo"),
            ("pr_bad_status", [make_record(rid="r1", status="delivered")], "PR status must be one of"),
            (
                "non_pr_bad_status",
                [make_record(rid="r1", kind="docs", status="merged", url="https://github.com/owner/project/commit/abc")],
                "non-PR status must be 'delivered'",
            ),
            ("missing_summary", [make_record(rid="r1", summary="   ")], "missing 'summary'"),
            ("summary_too_long", [make_record(rid="r1", summary="x" * 301)], "summary is too long"),
            ("record_not_object", ["not an object"], "must be an object"),
        ]
        for name, records, expected in cases:
            with self.subTest(case=name):
                self._assert_invalid(records, expected)

    def test_rejects_duplicate_ids(self):
        records = [
            make_record(rid="same-id", url="https://github.com/owner/project/pull/1"),
            make_record(rid="same-id", url="https://github.com/owner/project/pull/2"),
        ]
        self._assert_invalid(records, "duplicate id")

    def test_rejects_duplicate_urls_with_normalisation(self):
        base_url = "https://github.com/owner/project/pull/1"
        variants = [
            ("trailing_slash", base_url + "/"),
            ("fragment", base_url + "#issuecomment-123"),
            ("case", "https://github.com/Owner/Project/pull/1"),
            ("slash_and_fragment", "https://github.com/OWNER/PROJECT/pull/1/#discussion_r1"),
        ]
        for name, dup_url in variants:
            with self.subTest(variant=name):
                records = [
                    make_record(rid="first", url=base_url),
                    make_record(rid="second", url=dup_url),
                ]
                self._assert_invalid(records, "duplicate upstream url")

    def test_rejects_bad_version(self):
        self._assert_invalid([make_record()], "version must be 1", version=2)

    def test_validates_volunteers(self):
        valid = {
            "github": "alice",
            "display_name": "Alice",
            "skills": ["python"],
            "interests": ["docs"],
            "timezone": "UTC+8",
            "intro": "Happy to review small Python PRs.",
            "links": [{"label": "GitHub", "url": "https://github.com/alice"}],
        }
        self.write_records([])

        # A well-formed volunteer passes.
        write_json(self.repo / "data" / "volunteers.json", {"version": 1, "volunteers": [valid]})
        proc = run_script(self.repo, "validate.py")
        self.assertEqual(proc.returncode, 0, proc_output(proc))

        cases = [
            ("duplicate_login", [valid, dict(valid, github="Alice")], "duplicate volunteer"),
            ("bad_login", [dict(valid, github="@alice")], "invalid github login"),
            ("bad_skills", [dict(valid, skills="python")], "'skills' must be a list of strings"),
            ("bad_links_url", [dict(valid, links=[{"label": "x", "url": "http://example.com"}])], "links[0]"),
            ("bad_links_type", [dict(valid, links="nope")], "'links' must be a list"),
            ("bad_display_name", [dict(valid, display_name=123)], "'display_name' must be a string"),
        ]
        for name, volunteers, expected in cases:
            with self.subTest(case=name):
                write_json(self.repo / "data" / "volunteers.json", {"version": 1, "volunteers": volunteers})
                proc = run_script(self.repo, "validate.py")
                output = proc_output(proc)
                self.assertNotEqual(proc.returncode, 0, f"validation unexpectedly passed:\n{output}")
                self.assertIn(expected, output)


# ---------------------------------------------------------------------------
# add_contribution.py + build.py
# ---------------------------------------------------------------------------

class AddContributionTests(RepoCopyTestCase):
    def test_add_contribution_validates_builds_and_check_detects_drift(self):
        contrib_path = self.repo / "data" / "contributions.json"
        before_records = read_json(contrib_path).get("records", [])
        before_data = read_json(self.repo / "docs" / "data.json")
        before_readme = (self.repo / "README.md").read_text(encoding="utf-8")

        url = "https://github.com/test-owner/test-project/pull/987654"
        summary = "Add regression tests for the empty configuration file loader."
        proc = run_script(
            self.repo,
            "add_contribution.py",
            "--contributor", "alice",
            "--co-contributors", "bob, carol",
            "--kind", "pr",
            "--repo", "test-owner/test-project",
            "--url", url,
            "--status", "merged",
            "--summary", summary,
            "--date", "2026-12-30",
        )
        self.assertEqual(proc.returncode, 0, proc_output(proc))

        # The record was appended and persisted.
        after_contrib = read_json(contrib_path)
        after_records = after_contrib["records"]
        self.assertEqual(len(after_records), len(before_records) + 1)
        added = [r for r in after_records if r.get("url") == url]
        self.assertEqual(len(added), 1)
        record = added[0]
        self.assertEqual(record["contributor"], "alice")
        self.assertEqual(record["co_contributors"], ["bob", "carol"])
        self.assertEqual(record["kind"], "pr")
        self.assertEqual(record["repo"], "test-owner/test-project")
        self.assertEqual(record["status"], "merged")
        self.assertEqual(record["date"], "2026-12-30")
        self.assertEqual(record["summary"], summary)
        self.assertTrue(record["id"])

        # validate.py accepts the updated data.
        val = run_script(self.repo, "validate.py")
        self.assertEqual(val.returncode, 0, proc_output(val))

        # build.py output was refreshed by add_contribution.py.
        data = read_json(self.repo / "docs" / "data.json")
        self.assertIn(url, [r.get("url") for r in data["records"]])
        stats = data["stats"]
        self.assertEqual(stats["records_total"], before_data["stats"]["records_total"] + 1)
        self.assertEqual(stats["pr_total"], before_data["stats"]["pr_total"] + 1)
        self.assertEqual(stats["merged"], before_data["stats"]["merged"] + 1)
        self.assertEqual(stats["accepted"], stats["merged"] + stats["accepted_manually"])
        self.assertGreaterEqual(stats["contributors"], before_data["stats"]["contributors"] + 1)

        people = {v["github"]: v for v in data["volunteers"]}
        for login in ("alice", "bob", "carol"):
            self.assertIn(login, people)
            self.assertEqual(people[login]["accepted"], 1)

        contributions_md = (self.repo / "CONTRIBUTIONS.md").read_text(encoding="utf-8")
        self.assertIn(url, contributions_md)
        hall_of_fame = (self.repo / "HALL_OF_FAME.md").read_text(encoding="utf-8")
        self.assertIn("alice", hall_of_fame.lower())

        accepted_badge = read_json(self.repo / "docs" / "badges" / "accepted-prs.json")
        self.assertEqual(accepted_badge["message"], str(stats["accepted"]))
        contributors_badge = read_json(self.repo / "docs" / "badges" / "contributors.json")
        self.assertEqual(contributors_badge["message"], str(stats["contributors"]))

        # README's generated stats block changed (do not assert on its wording).
        after_readme = (self.repo / "README.md").read_text(encoding="utf-8")
        self.assertNotEqual(after_readme, before_readme)

        # Freshly generated files pass --check.
        check = run_script(self.repo, "build.py", "--check")
        self.assertEqual(check.returncode, 0, proc_output(check))

        # Corrupt a generated file and confirm --check reports drift.
        with open(self.repo / "CONTRIBUTIONS.md", "a", encoding="utf-8", newline="\n") as f:
            f.write("\nmanually corrupted line\n")
        drift = run_script(self.repo, "build.py", "--check")
        self.assertNotEqual(drift.returncode, 0, proc_output(drift))
        self.assertIn("CONTRIBUTIONS.md", proc_output(drift))


# ---------------------------------------------------------------------------
# build.py statistics, de-duplication and tiers
# ---------------------------------------------------------------------------

class BuildStatsTests(RepoCopyTestCase):
    def test_status_counts_and_other_deliveries(self):
        records = [
            make_record("s1", "alice", [], "pr", url="https://github.com/owner/project/pull/1", status="merged"),
            make_record("s2", "alice", [], "pr", url="https://github.com/owner/project/pull/2", status="accepted_manually"),
            make_record("s3", "bob", [], "pr", url="https://github.com/owner/project/pull/3", status="open"),
            make_record("s4", "bob", [], "pr", url="https://github.com/owner/project/pull/4", status="closed_unaccepted"),
            make_record("s5", "carol", [], "docs", url="https://github.com/owner/project/commit/aaa", status="delivered", summary="Document the setup steps."),
            make_record("s6", "carol", [], "review", url="https://github.com/owner/project/pull/6#pullrequestreview-1", status="delivered", summary="Review the release."),
        ]
        data = self.build(records)
        stats = data["stats"]

        self.assertEqual(stats["records_total"], 6)
        self.assertEqual(stats["pr_total"], 4)
        self.assertEqual(stats["merged"], 1)
        self.assertEqual(stats["accepted_manually"], 1)
        self.assertEqual(stats["open"], 1)
        self.assertEqual(stats["closed_unaccepted"], 1)
        self.assertEqual(stats["accepted"], 2)
        self.assertEqual(stats["accepted"], stats["merged"] + stats["accepted_manually"])
        # Non-PR deliveries are counted separately and do not inflate PR stats.
        self.assertEqual(stats["other_total"], 2)
        self.assertEqual(stats["contributors"], 3)
        self.assertEqual(stats["projects"], 1)

        people = {v["github"]: v for v in data["volunteers"]}
        self.assertEqual(set(people), {"alice", "bob", "carol"})

        self.assertEqual(people["alice"]["pr_total"], 2)
        self.assertEqual(people["alice"]["merged"], 1)
        self.assertEqual(people["alice"]["accepted_manually"], 1)
        self.assertEqual(people["alice"]["accepted"], 2)
        self.assertEqual(people["alice"]["other"], 0)
        self.assertEqual(people["alice"]["tier"], "Rising Hand")

        self.assertEqual(people["bob"]["pr_total"], 2)
        self.assertEqual(people["bob"]["pr_open"], 1)
        self.assertEqual(people["bob"]["accepted"], 0)
        self.assertEqual(people["bob"]["other"], 0)
        self.assertEqual(people["bob"]["tier"], "Newcomer")

        self.assertEqual(people["carol"]["pr_total"], 0)
        self.assertEqual(people["carol"]["accepted"], 0)
        self.assertEqual(people["carol"]["other"], 2)
        self.assertEqual(people["carol"]["tier"], "Newcomer")

        by_id = {r["id"]: r for r in data["records"]}
        self.assertEqual(by_id["s2"]["status_label"], "Accepted manually")
        self.assertEqual(by_id["s5"]["kind_label"], "Documentation")
        self.assertEqual(by_id["s5"]["status_label"], "Delivered")

        accepted_badge = read_json(self.repo / "docs" / "badges" / "accepted-prs.json")
        self.assertEqual(accepted_badge["message"], "2")
        contributors_badge = read_json(self.repo / "docs" / "badges" / "contributors.json")
        self.assertEqual(contributors_badge["message"], "3")

    def test_duplicate_url_variants_count_once_but_co_contributors_are_credited(self):
        co = ["bob", "carol"]
        records = [
            make_record(
                "dup-1", "alice", co,
                url="https://github.com/Owner/Project/pull/42",
                status="merged", date="2026-01-05",
            ),
            make_record(
                "dup-2", "alice", co,
                url="https://github.com/owner/project/pull/42/",
                status="merged", date="2026-01-05",
            ),
            make_record(
                "dup-3", "alice", co,
                url="https://github.com/owner/project/pull/42#discussion_r123",
                status="merged", date="2026-01-05",
            ),
        ]
        data = self.build(records)
        stats = data["stats"]

        # Three URL spellings of one PR: counted exactly once site-wide.
        self.assertEqual(stats["records_total"], 1)
        self.assertEqual(stats["pr_total"], 1)
        self.assertEqual(stats["merged"], 1)
        self.assertEqual(stats["accepted"], 1)
        self.assertEqual(len(data["records"]), 1)
        self.assertEqual(stats["contributors"], 3)

        # Every co-contributor is still credited for the PR.
        people = {v["github"]: v for v in data["volunteers"]}
        self.assertEqual(set(people), {"alice", "bob", "carol"})
        for login in ("alice", "bob", "carol"):
            with self.subTest(person=login):
                self.assertEqual(people[login]["accepted"], 1)
                self.assertEqual(people[login]["pr_total"], 1)
                self.assertEqual(people[login]["merged"], 1)
                self.assertEqual(people[login]["tier"], "Rising Hand")

    def test_tier_boundaries(self):
        # Each entry: (login, number of accepted PRs, number of open PRs).
        specs = [
            ("user0", 0, 1),
            ("user1", 1, 0),
            ("user2", 2, 0),
            ("user3", 3, 0),
            ("user9", 9, 0),
            ("user10", 10, 0),
        ]
        records = []
        pr_number = 0
        for login, accepted, open_count in specs:
            for i in range(accepted):
                pr_number += 1
                status = "accepted_manually" if i == accepted - 1 else "merged"
                records.append(make_record(
                    rid=f"tier-{login}-{i}",
                    contributor=login,
                    co=[],
                    url=f"https://github.com/owner/project/pull/{pr_number}",
                    status=status,
                    date="2026-02-01",
                ))
            for i in range(open_count):
                pr_number += 1
                records.append(make_record(
                    rid=f"tier-{login}-open-{i}",
                    contributor=login,
                    co=[],
                    url=f"https://github.com/owner/project/pull/{pr_number}",
                    status="open",
                    date="2026-02-02",
                ))

        data = self.build(records)
        people = {v["github"]: v for v in data["volunteers"]}

        expected = {
            "user0": (0, "Newcomer", "newcomer"),
            "user1": (1, "Rising Hand", "rising"),
            "user2": (2, "Rising Hand", "rising"),
            "user3": (3, "Skilled Hand", "skilled"),
            "user9": (9, "Skilled Hand", "skilled"),
            "user10": (10, "Core Hand", "core"),
        }
        for login, (accepted, label, key) in expected.items():
            with self.subTest(person=login, accepted=accepted):
                self.assertIn(login, people)
                person = people[login]
                self.assertEqual(person["accepted"], accepted)
                self.assertEqual(person["tier"], label)
                self.assertEqual(person["tier_key"], key)

        stats = data["stats"]
        self.assertEqual(stats["accepted"], 25)
        self.assertEqual(stats["open"], 1)
        self.assertEqual(stats["accepted"], stats["merged"] + stats["accepted_manually"])


# ---------------------------------------------------------------------------
# sync_requests.py
# ---------------------------------------------------------------------------

class SyncRequestsTests(RepoCopyTestCase):
    def _write_issues(self):
        issues = [
            {
                "number": 12,
                "title": "Need help with a flaky test",
                "url": "https://github.com/owner/project/issues/12",
                "body": (
                    "The test fails on Windows.\n\n"
                    "```\nTraceback: boom\n```\n"
                    "**Repro**: run `pytest` <!-- hidden note -->"
                ),
                "labels": [{"name": "help wanted"}, {"name": "tests"}],
                "createdAt": "2026-03-01T10:00:00Z",
                "updatedAt": "2026-03-03T10:00:00Z",
                "author": {"login": "requester1"},
            },
            {
                "number": 7,
                "title": "Announcement",
                "url": "https://github.com/owner/project/issues/7",
                "body": "Not a request",
                "labels": [{"name": "community"}],
                "createdAt": "2026-03-01T09:00:00Z",
                "updatedAt": "2026-03-04T09:00:00Z",
                "author": {"login": "someone"},
            },
            {
                "number": 9,
                "title": "Small docs fix",
                "url": "https://github.com/owner/project/issues/9",
                "body": "x" * 400,
                "labels": [{"name": "help wanted"}],
                "createdAt": "2026-03-02T09:00:00Z",
                "updatedAt": "2026-03-05T09:00:00Z",
                "author": {"login": "requester2"},
            },
            {
                "number": 15,
                "title": "Good first issue",
                "url": "https://github.com/owner/project/issues/15",
                "body": "Starter task",
                "labels": [{"name": "good first issue"}],
                "createdAt": "2026-03-02T10:00:00Z",
                "updatedAt": "2026-03-02T10:00:00Z",
                "author": {"login": "requester3"},
            },
        ]
        write_json(self.repo / "issues.json", issues)

    def test_filters_by_label_and_writes_expected_fields(self):
        self._write_issues()
        proc = run_script(
            self.repo, "sync_requests.py",
            "issues.json", "docs/requests.json", "--label", "help wanted",
        )
        self.assertEqual(proc.returncode, 0, proc_output(proc))
        self.assertIn("Wrote 2 open request(s)", proc.stdout)

        out = read_json(self.repo / "docs" / "requests.json")
        self.assertEqual(out["version"], 1)
        self.assertRegex(out["generated_at"], r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z$")

        requests = out["requests"]
        # Only "help wanted" issues remain, sorted by updated_at descending.
        self.assertEqual([r["number"] for r in requests], [9, 12])

        by_number = {r["number"]: r for r in requests}
        r12 = by_number[12]
        self.assertEqual(r12["title"], "Need help with a flaky test")
        self.assertEqual(r12["url"], "https://github.com/owner/project/issues/12")
        self.assertEqual(r12["author"], "requester1")
        self.assertEqual(r12["labels"], ["help wanted", "tests"])
        self.assertEqual(r12["created_at"], "2026-03-01T10:00:00Z")
        self.assertEqual(r12["updated_at"], "2026-03-03T10:00:00Z")
        self.assertTrue(r12["excerpt"].startswith("The test fails on Windows."))
        self.assertNotIn("Traceback", r12["excerpt"])
        self.assertNotIn("```", r12["excerpt"])
        self.assertNotIn("hidden note", r12["excerpt"])
        self.assertLessEqual(len(r12["excerpt"]), 180)

        r9 = by_number[9]
        self.assertEqual(r9["author"], "requester2")
        self.assertEqual(r9["labels"], ["help wanted"])
        self.assertLessEqual(len(r9["excerpt"]), 180)
        self.assertTrue(r9["excerpt"].endswith("\u2026"))
        self.assertEqual(r9["excerpt"], "x" * 179 + "\u2026")

    def test_custom_label_and_output_directory(self):
        self._write_issues()
        out_path = self.repo / "generated" / "nested" / "requests.json"
        proc = run_script(
            self.repo, "sync_requests.py",
            "issues.json", "generated/nested/requests.json",
            "--label", "good first issue",
        )
        self.assertEqual(proc.returncode, 0, proc_output(proc))
        self.assertTrue(out_path.is_file())
        out = read_json(out_path)
        self.assertEqual([r["number"] for r in out["requests"]], [15])
        self.assertEqual(out["requests"][0]["author"], "requester3")
        self.assertEqual(out["requests"][0]["excerpt"], "Starter task")


# ---------------------------------------------------------------------------
# Repository invariants (read-only checks on the real files)
# ---------------------------------------------------------------------------

class RepositoryInvariantTests(unittest.TestCase):
    # Assembled at runtime from smaller pieces so the banned strings themselves
    # do not appear verbatim in this test file or in its compiled bytecode.
    _FORBIDDEN_PARTS = [
        ["\u7b97\u529b", "\u4e0b\u4e61"],
        ["suan", "li"],
        ["wanhen", "ger"],
        ["\u8d5b\u535a", "\u6276\u8d2b"],
        ["\u5c0f\u767d", "\u9f99"],
    ]
    _FORBIDDEN = re.compile(
        "|".join("".join(parts) for parts in _FORBIDDEN_PARTS),
        re.IGNORECASE,
    )

    def test_repository_contains_no_forbidden_terms(self):
        skip_dirs = {".git", "__pycache__", ".pytest_cache", ".mypy_cache", ".venv", "venv", "node_modules"}
        offenders = []
        for dirpath, dirnames, filenames in os.walk(REPO_ROOT):
            dirnames[:] = sorted(d for d in dirnames if d not in skip_dirs)
            for name in sorted(filenames):
                path = Path(dirpath) / name
                rel = path.relative_to(REPO_ROOT).as_posix()
                if self._FORBIDDEN.search(rel):
                    offenders.append(rel)
                    continue
                try:
                    text = path.read_text(encoding="utf-8", errors="ignore")
                except OSError:
                    continue
                if self._FORBIDDEN.search(text):
                    offenders.append(rel)
        self.assertEqual(offenders, [], f"forbidden terms found in: {offenders}")

    def test_readme_contains_stats_markers(self):
        readme = (REPO_ROOT / "README.md").read_text(encoding="utf-8")
        start = readme.find("<!-- STATS:START -->")
        end = readme.find("<!-- STATS:END -->")
        self.assertNotEqual(start, -1, "README.md is missing <!-- STATS:START -->")
        self.assertNotEqual(end, -1, "README.md is missing <!-- STATS:END -->")
        self.assertLess(start, end, "STATS markers are out of order")

    def test_nine_readme_files_exist(self):
        expected = [
            "README.md",
            "README.zh-CN.md",
            "README.ja.md",
            "README.ko.md",
            "README.es.md",
            "README.de.md",
            "README.fr.md",
            "README.pt-BR.md",
            "README.ru.md",
        ]
        for name in expected:
            with self.subTest(file=name):
                path = REPO_ROOT / name
                self.assertTrue(path.is_file(), f"missing {name}")
                self.assertGreater(path.stat().st_size, 0, f"empty {name}")
        readmes = [
            p for p in REPO_ROOT.iterdir()
            if p.is_file() and p.name.startswith("README") and p.name.endswith(".md")
        ]
        self.assertGreaterEqual(len(readmes), 9)

    def test_launch_docs_exist(self):
        launch_dir = REPO_ROOT / "docs" / "launch"
        self.assertTrue(launch_dir.is_dir(), "docs/launch directory is missing")
        required = ["launch-plan.md", "posts.md", "positioning.md", "seed-content.md"]
        for name in required:
            with self.subTest(doc=f"docs/launch/{name}"):
                path = launch_dir / name
                self.assertTrue(path.is_file(), f"missing docs/launch/{name}")
                self.assertGreater(path.stat().st_size, 0, f"empty docs/launch/{name}")
        for path in launch_dir.glob("*.md"):
            with self.subTest(doc=str(path.name)):
                self.assertGreater(path.stat().st_size, 0, f"empty docs/launch/{path.name}")


if __name__ == "__main__":
    unittest.main()
