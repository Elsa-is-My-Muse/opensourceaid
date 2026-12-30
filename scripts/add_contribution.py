#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Append one verified contribution to data/contributions.json, then validate & rebuild.

Example:
  python scripts/add_contribution.py \
    --contributor alice --kind pr --repo owner/project \
    --url https://github.com/owner/project/pull/42 --status merged \
    --summary "Fix the YAML loader so empty files no longer crash the CLI." \
    --date 2026-12-30
"""
from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys
from datetime import date

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))


def main(argv=None) -> int:
    p = argparse.ArgumentParser(description="Add a verified contribution record.")
    p.add_argument("--contributor", required=True, help="GitHub login of the main contributor")
    p.add_argument("--co-contributors", default="", help="Comma-separated GitHub logins")
    p.add_argument("--kind", default="pr", choices=["pr", "patch", "review", "repro", "docs", "test", "translation", "other"])
    p.add_argument("--repo", required=True, help="Upstream repository as owner/name")
    p.add_argument("--url", required=True, help="Public https link to the PR / issue / commit")
    p.add_argument("--status", default="", help="PR: merged | accepted_manually | open | closed_unaccepted (default: open). Non-PR: delivered")
    p.add_argument("--date", default=date.today().isoformat(), help="YYYY-MM-DD")
    p.add_argument("--summary", required=True, help="One-line description of what was done")
    p.add_argument("--id", default="", help="Optional explicit record id")
    args = p.parse_args(argv)

    status = args.status.strip()
    if args.kind == "pr":
        status = status or "open"
    else:
        status = status or "delivered"

    co = [c.strip() for c in args.co_contributors.split(",") if c.strip()]
    slug = re.sub(r"[^a-z0-9]+", "-", (args.repo.split("/")[-1] or "repo").lower()).strip("-")
    tail = re.sub(r"[^0-9a-zA-Z]+", "", args.url.rstrip("/").split("/")[-1]) or "0"
    rid = args.id.strip() or f"{args.date}-{slug}-{tail}"

    path = os.path.join(ROOT, "data", "contributions.json")
    with open(path, "r", encoding="utf-8-sig") as f:
        data = json.load(f)
    record = {
        "id": rid,
        "contributor": args.contributor.strip(),
        "co_contributors": co,
        "kind": args.kind,
        "repo": args.repo.strip(),
        "url": args.url.strip(),
        "status": status,
        "date": args.date.strip(),
        "summary": " ".join(args.summary.split()),
    }
    data.setdefault("records", []).append(record)
    data["records"] = sorted(data["records"], key=lambda r: (r.get("date", ""), r.get("id", "")), reverse=True)
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
        f.write("\n")
    print("Appended record", rid)

    for script in ("validate.py", "build.py"):
        rc = subprocess.call([sys.executable, os.path.join(ROOT, "scripts", script)])
        if rc != 0:
            print(f"{script} failed; fix the data and run it again.")
            return rc
    return 0


if __name__ == "__main__":
    sys.exit(main())
