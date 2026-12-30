# -*- coding: utf-8 -*-
"""Tests for the ops task ledger script (stdlib unittest only)."""
from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
SCRIPT_TIMEOUT = 60


def _ignore_for_copy(directory, names):
    ignored = {".git", "__pycache__", ".pytest_cache", ".mypy_cache"}
    return [n for n in names if n in ignored]


def copy_repo(tmpdir: str) -> Path:
    dst = Path(tmpdir) / "repo"
    shutil.copytree(REPO_ROOT, dst, ignore=_ignore_for_copy)
    return dst


def run_ops(repo: Path, *args: str) -> subprocess.CompletedProcess:
    env = dict(os.environ)
    env["PYTHONUTF8"] = "1"
    env["PYTHONIOENCODING"] = "utf-8"
    env["PYTHONDONTWRITEBYTECODE"] = "1"
    return subprocess.run(
        [sys.executable, str(repo / "scripts" / "ops.py"), *args],
        cwd=str(repo), env=env, capture_output=True, text=True,
        encoding="utf-8", errors="replace", timeout=SCRIPT_TIMEOUT,
    )


def write_tasks(repo: Path, tasks):
    path = repo / "ops" / "tasks.json"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps({"version": 1, "tasks": tasks}, indent=2) + "\n", encoding="utf-8")


def read_tasks(repo: Path):
    return json.loads((repo / "ops" / "tasks.json").read_text(encoding="utf-8"))


class OpsTestCase(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.repo = copy_repo(self._tmp.name)
        write_tasks(self.repo, [])

    def tearDown(self):
        self._tmp.cleanup()


class ValidateOpsTests(OpsTestCase):
    def test_validate_empty_ledger(self):
        proc = run_ops(self.repo, "validate")
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)

    def test_validate_reports_duplicate_key(self):
        write_tasks(self.repo, [
            {"id": "osa-1", "title": "a", "kind": "development", "role": "developer-1",
             "status": "ready", "dedupe_key": "o/r#1"},
            {"id": "osa-2", "title": "b", "kind": "development", "role": "developer-2",
             "status": "ready", "dedupe_key": "o/r#1"},
        ])
        proc = run_ops(self.repo, "validate")
        self.assertEqual(proc.returncode, 1)
        self.assertIn("already held", proc.stdout)

    def test_validate_unknown_role_and_dep(self):
        write_tasks(self.repo, [
            {"id": "osa-1", "title": "a", "kind": "development", "role": "ghost",
             "status": "ready", "deps": ["missing"]},
        ])
        proc = run_ops(self.repo, "validate")
        self.assertEqual(proc.returncode, 1)
        out = proc.stdout
        self.assertIn("unknown role", out)
        self.assertIn("unknown dependency", out)

    def test_validate_enforces_concurrency_cap(self):
        team = json.loads((Path(__file__).resolve().parent.parent / "ops" / "team.json").read_text(encoding="utf-8"))
        cap = int(team["concurrency_rules"]["max_active_tasks"])
        tasks = [
            {"id": f"osa-{i}", "title": "t", "kind": "development", "role": "developer-1",
             "status": "in_progress"}
            for i in range(cap + 1)
        ]
        write_tasks(self.repo, tasks)
        proc = run_ops(self.repo, "validate")
        self.assertEqual(proc.returncode, 1)
        self.assertIn("concurrency cap", proc.stdout)


class AddAndDedupeTests(OpsTestCase):
    def test_add_sets_ready_and_dedupe(self):
        proc = run_ops(self.repo, "add", "--id", "osa-1", "--title", "Fix bug",
                       "--kind", "development", "--role", "developer-1",
                       "--repo", "owner/repo", "--issue", "42")
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        t = read_tasks(self.repo)["tasks"][0]
        self.assertEqual(t["status"], "ready")
        self.assertEqual(t["dedupe_key"], "owner/repo#42")
        self.assertEqual(t["max_retries"], 3)
        proc = run_ops(self.repo, "add", "--id", "osa-2", "--title", "Again",
                       "--kind", "development", "--role", "developer-2",
                       "--repo", "owner/repo", "--issue", "42")
        self.assertEqual(proc.returncode, 1)
        self.assertIn("Duplicate", proc.stdout)

    def test_add_with_deps_stays_pending(self):
        run_ops(self.repo, "add", "--id", "osa-1", "--title", "parent",
                "--kind", "test", "--role", "tester")
        proc = run_ops(self.repo, "add", "--id", "osa-2", "--title", "child",
                       "--kind", "review", "--role", "reviewer", "--deps", "osa-1")
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        t = [x for x in read_tasks(self.repo)["tasks"] if x["id"] == "osa-2"][0]
        self.assertEqual(t["status"], "pending")

    def test_unknown_role_rejected(self):
        proc = run_ops(self.repo, "add", "--id", "osa-1", "--title", "x",
                       "--kind", "development", "--role", "nope")
        self.assertEqual(proc.returncode, 1)


class WorkflowTests(OpsTestCase):
    def test_claim_respects_deps_and_transitions(self):
        run_ops(self.repo, "add", "--id", "osa-1", "--title", "dev",
                "--kind", "development", "--role", "developer-1")
        proc = run_ops(self.repo, "claim", "--id", "osa-1", "--owner", "developer-1")
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        t = read_tasks(self.repo)["tasks"][0]
        self.assertEqual(t["status"], "in_progress")
        self.assertIsNotNone(t["lease_expires_at"])
        # illegal transition: in_progress -> ready is not allowed
        proc = run_ops(self.repo, "update", "--id", "osa-1", "--status", "ready")
        self.assertEqual(proc.returncode, 1)
        self.assertIn("Illegal transition", proc.stdout)
        # valid flow
        for status in ("testing", "review", "awaiting_owner_approval", "done"):
            proc = run_ops(self.repo, "update", "--id", "osa-1", "--status", status)
            self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)

    def test_retry_limit(self):
        run_ops(self.repo, "add", "--id", "osa-1", "--title", "dev",
                "--kind", "development", "--role", "developer-1")
        for i in range(3):
            proc = run_ops(self.repo, "retry", "--id", "osa-1", "--reason", f"fail {i}")
            self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        proc = run_ops(self.repo, "retry", "--id", "osa-1", "--reason", "too many")
        self.assertEqual(proc.returncode, 1)
        self.assertIn("3/3", proc.stdout)

    def test_next_lists_only_unblocked(self):
        run_ops(self.repo, "add", "--id", "osa-1", "--title", "parent",
                "--kind", "development", "--role", "developer-1")
        run_ops(self.repo, "add", "--id", "osa-2", "--title", "child",
                "--kind", "review", "--role", "reviewer", "--deps", "osa-1")
        proc = run_ops(self.repo, "next")
        self.assertIn("osa-1", proc.stdout)
        self.assertNotIn("osa-2", proc.stdout)

    def test_daily_report_sections(self):
        run_ops(self.repo, "add", "--id", "osa-1", "--title", "Fix CAN bug",
                "--kind", "development", "--role", "developer-1",
                "--repo", "owner/repo", "--issue", "7")
        run_ops(self.repo, "claim", "--id", "osa-1", "--owner", "developer-1")
        run_ops(self.repo, "update", "--id", "osa-1", "--status", "testing")
        run_ops(self.repo, "update", "--id", "osa-1", "--status", "review")
        run_ops(self.repo, "update", "--id", "osa-1", "--status", "awaiting_owner_approval",
                "--evidence", "ops/approvals/osa-1.md")
        proc = run_ops(self.repo, "daily", "--date", "2026-12-30", "--write")
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        report = self.repo / "ops" / "reports" / "daily-2026-12-30.md"
        self.assertTrue(report.exists())
        text = report.read_text(encoding="utf-8")
        for n in range(1, 11):
            self.assertIn(f"## {n}.", text)
        self.assertIn("osa-1", text)
        self.assertIn("ops/approvals/osa-1.md", text)


if __name__ == "__main__":
    unittest.main()
