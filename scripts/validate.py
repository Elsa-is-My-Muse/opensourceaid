#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Validate data/*.json for OpenSourceAid (stdlib only)."""
from __future__ import annotations

import json
import os
import re
import sys
from datetime import datetime

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

LOGIN_RE = re.compile(r"^[A-Za-z0-9](?:[A-Za-z0-9-]{0,38})$")
REPO_RE = re.compile(r"^[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+$")
URL_RE = re.compile(r"^https://[^\s]+$")
DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")

PR_STATUSES = {"merged", "accepted_manually", "open", "closed_unaccepted"}
NON_PR_KINDS = {"patch", "review", "repro", "docs", "test", "translation", "other"}


def load(rel):
    path = os.path.join(ROOT, rel)
    with open(path, "r", encoding="utf-8-sig") as f:
        return json.load(f)


def main() -> int:
    errors: list[str] = []

    def err(msg: str):
        errors.append(msg)

    # ---- meta ----
    try:
        meta = load("data/meta.json")
        if not isinstance(meta, dict):
            err("data/meta.json: top level must be an object")
        else:
            for key in ("name", "tagline", "repo"):
                if not isinstance(meta.get(key), str) or not meta[key].strip():
                    err(f"data/meta.json: missing string field '{key}'")
    except Exception as e:
        err(f"data/meta.json: cannot load: {e}")
        meta = {}

    # ---- contributions ----
    try:
        contrib = load("data/contributions.json")
    except Exception as e:
        err(f"data/contributions.json: cannot load: {e}")
        contrib = {}
    if isinstance(contrib, dict) and contrib.get("version") != 1:
        err("data/contributions.json: version must be 1")
    records = contrib.get("records") if isinstance(contrib, dict) else None
    if not isinstance(records, list):
        err("data/contributions.json: 'records' must be a list")
        records = []
    seen_ids = set()
    seen_urls = set()
    for i, r in enumerate(records):
        where = f"data/contributions.json records[{i}]"
        if not isinstance(r, dict):
            err(f"{where}: must be an object")
            continue
        rid = r.get("id", "")
        if not isinstance(rid, str) or not rid.strip():
            err(f"{where}: missing 'id'")
        elif rid in seen_ids:
            err(f"{where}: duplicate id '{rid}'")
        else:
            seen_ids.add(rid)
        login = r.get("contributor", "")
        if not isinstance(login, str) or not LOGIN_RE.match(login):
            err(f"{where}: invalid contributor GitHub login '{login}'")
        co = r.get("co_contributors", [])
        if co is not None and not isinstance(co, list):
            err(f"{where}: 'co_contributors' must be a list")
            co = []
        co_seen = set()
        if isinstance(login, str) and login:
            co_seen.add(login.lower())
        for c in co or []:
            if not isinstance(c, str) or not LOGIN_RE.match(c):
                err(f"{where}: invalid co-contributor login '{c}'")
            elif isinstance(login, str) and c.lower() == login.lower():
                err(f"{where}: co_contributors repeats the main contributor")
            elif c.lower() in co_seen:
                err(f"{where}: duplicate co-contributor '{c}'")
            else:
                co_seen.add(c.lower())
        kind = r.get("kind", "pr")
        if kind != "pr" and kind not in NON_PR_KINDS:
            err(f"{where}: invalid kind '{kind}'")
        repo = r.get("repo", "")
        if not isinstance(repo, str) or not REPO_RE.match(repo):
            err(f"{where}: invalid repo '{repo}' (expected owner/name)")
        url = r.get("url", "")
        if not isinstance(url, str) or not URL_RE.match(url):
            err(f"{where}: invalid url '{url}' (must start with https://)")
        else:
            key = url.split("#", 1)[0].rstrip("/").lower()
            if key in seen_urls:
                err(f"{where}: duplicate upstream url '{url}'")
            seen_urls.add(key)
        date = r.get("date", "")
        if not isinstance(date, str) or not DATE_RE.match(date):
            err(f"{where}: invalid date '{date}' (expected YYYY-MM-DD)")
        else:
            try:
                datetime.strptime(date, "%Y-%m-%d")
            except ValueError:
                err(f"{where}: invalid calendar date '{date}'")
        status = r.get("status", "")
        if kind == "pr":
            if status not in PR_STATUSES:
                err(f"{where}: PR status must be one of {sorted(PR_STATUSES)}, got '{status}'")
        else:
            if status not in ("delivered", ""):
                err(f"{where}: non-PR status must be 'delivered', got '{status}'")
        summary = r.get("summary", "")
        if not isinstance(summary, str) or not summary.strip():
            err(f"{where}: missing 'summary'")
        elif len(summary) > 300:
            err(f"{where}: summary is too long ({len(summary)} > 300 chars)")

    # ---- volunteers ----
    try:
        vols = load("data/volunteers.json")
    except Exception as e:
        err(f"data/volunteers.json: cannot load: {e}")
        vols = {}
    if isinstance(vols, dict) and vols.get("version") != 1:
        err("data/volunteers.json: version must be 1")
    vlist = vols.get("volunteers") if isinstance(vols, dict) else None
    if not isinstance(vlist, list):
        err("data/volunteers.json: 'volunteers' must be a list")
        vlist = []
    seen_logins = set()
    for i, v in enumerate(vlist):
        where = f"data/volunteers.json volunteers[{i}]"
        if not isinstance(v, dict):
            err(f"{where}: must be an object")
            continue
        login = v.get("github", "")
        if not isinstance(login, str) or not LOGIN_RE.match(login):
            err(f"{where}: invalid github login '{login}'")
        elif login.lower() in seen_logins:
            err(f"{where}: duplicate volunteer '{login}'")
        else:
            seen_logins.add(login.lower())
        for field in ("display_name", "timezone", "intro"):
            if field in v and not isinstance(v[field], str):
                err(f"{where}: '{field}' must be a string")
        for field in ("skills", "interests"):
            if field in v:
                if not isinstance(v[field], list) or not all(isinstance(x, str) for x in v[field]):
                    err(f"{where}: '{field}' must be a list of strings")
        links = v.get("links", [])
        if links is not None:
            if not isinstance(links, list):
                err(f"{where}: 'links' must be a list")
            else:
                for j, link in enumerate(links):
                    if not isinstance(link, dict) or not URL_RE.match(str(link.get("url", ""))):
                        err(f"{where}: links[{j}] must be an object with an https url")

    if errors:
        print(f"Validation failed with {len(errors)} error(s):")
        for e in errors:
            print("  -", e)
        return 1
    print(f"OK: {len(records)} contribution record(s), {len(vlist)} volunteer(s) validated.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
