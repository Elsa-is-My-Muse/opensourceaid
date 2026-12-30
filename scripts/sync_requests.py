#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Turn `gh issue list --json ...` output into docs/requests.json for the dashboard.

Usage:
  gh issue list --state open --limit 100 \
    --json number,title,labels,createdAt,updatedAt,url,body,author > issues.json
  python scripts/sync_requests.py issues.json docs/requests.json [--label "help wanted"]
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys

DEFAULT_LABEL = "help wanted"
MAX_EXCERPT = 180


def clean_md(text: str) -> str:
    text = re.sub(r"<!--.*?-->", " ", text or "", flags=re.S)
    text = re.sub(r"```.*?```", " ", text, flags=re.S)
    text = re.sub(r"^\s*(?:[-*+]|\d+\.)\s+", " ", text, flags=re.M)
    text = re.sub(r"[#>*_`\[\]()!]", " ", text)
    return " ".join(text.split())


def main(argv=None) -> int:
    p = argparse.ArgumentParser()
    p.add_argument("input", help="JSON produced by `gh issue list`")
    p.add_argument("output", help="Where to write docs/requests.json")
    p.add_argument("--label", default=DEFAULT_LABEL, help="Only keep issues carrying this label")
    p.add_argument("--all", action="store_true", help="Keep every open issue regardless of label")
    args = p.parse_args(argv)

    with open(args.input, "r", encoding="utf-8") as f:
        issues = json.load(f)

    out = []
    for it in issues:
        labels = [l.get("name", "") for l in (it.get("labels") or [])]
        if not args.all and args.label not in labels:
            continue
        body = it.get("body") or ""
        excerpt = clean_md(body)
        if len(excerpt) > MAX_EXCERPT:
            excerpt = excerpt[: MAX_EXCERPT - 1].rstrip() + "…"
        out.append({
            "number": it.get("number"),
            "title": it.get("title", ""),
            "url": it.get("url", ""),
            "author": (it.get("author") or {}).get("login", ""),
            "labels": labels,
            "created_at": it.get("createdAt", ""),
            "updated_at": it.get("updatedAt", ""),
            "excerpt": excerpt,
        })
    out.sort(key=lambda r: r.get("updated_at", ""), reverse=True)

    os.makedirs(os.path.dirname(os.path.abspath(args.output)), exist_ok=True)
    with open(args.output, "w", encoding="utf-8", newline="\n") as f:
        json.dump({"version": 1, "generated_at": __import__("datetime").datetime.utcnow().strftime("%Y-%m-%dT%H:%M:%SZ"),
                   "requests": out}, f, ensure_ascii=False, indent=2)
        f.write("\n")
    print(f"Wrote {len(out)} open request(s) to {args.output}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
