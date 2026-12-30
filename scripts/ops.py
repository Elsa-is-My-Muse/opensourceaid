#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Persistent task ledger for the OpenSourceAid volunteer team (stdlib only).

The ledger lives in ``ops/tasks.json``.  It supports interrupt/resume, bounded
retries, de-duplication by upstream issue/PR key, status tracking and daily
report generation.  Upstream write actions (opening PRs, issues or comments)
are never performed by this script; they require an owner approval recorded on
the task.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys
from datetime import datetime, timedelta, timezone

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TASKS_REL = "ops/tasks.json"
TEAM_REL = "ops/team.json"

STATES = [
    "pending", "ready", "dispatched", "in_progress", "testing", "review",
    "awaiting_owner_approval", "blocked", "failed", "done", "cancelled",
]
# States in which a task still occupies its dedupe key.
ACTIVE_STATES = {
    "pending", "ready", "dispatched", "in_progress", "testing", "review",
    "awaiting_owner_approval", "blocked",
}
# State in which a task holds a dedupe key after finishing.
RESERVED_STATES = ACTIVE_STATES | {"failed"}

# state -> allowed next states
TRANSITIONS = {
    "pending": {"ready", "cancelled"},
    "ready": {"in_progress", "blocked", "cancelled"},
    "dispatched": {"in_progress", "blocked", "failed", "cancelled"},
    "in_progress": {"testing", "review", "awaiting_owner_approval", "blocked", "failed", "done", "cancelled"},
    "testing": {"review", "in_progress", "blocked", "failed", "cancelled"},
    "review": {"awaiting_owner_approval", "in_progress", "blocked", "failed", "cancelled"},
    "awaiting_owner_approval": {"done", "in_progress", "blocked", "cancelled"},
    "blocked": {"ready", "in_progress", "failed", "cancelled"},
    "failed": {"ready", "cancelled"},
    "done": set(),
    "cancelled": set(),
}

ID_RE = re.compile(r"^[a-z0-9][a-z0-9-]{2,63}$")
KEY_RE = re.compile(r"^[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+#\d+$")
KINDS = {"discovery", "evaluation", "development", "docs", "test", "review", "registration", "ops"}


def utcnow() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def load_json(rel: str):
    path = os.path.join(ROOT, rel)
    with open(path, "r", encoding="utf-8-sig") as f:
        return json.load(f)


def save_tasks(data) -> None:
    path = os.path.join(ROOT, TASKS_REL)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8", newline="\n") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
        f.write("\n")
    os.replace(tmp, path)


def load_team() -> dict:
    team = load_json(TEAM_REL)
    return {r["id"]: r for r in team.get("roles", [])}


def concurrency_cap() -> int:
    """Active-task cap from ops/team.json (concurrency_rules.max_active_tasks)."""
    try:
        team = load_json(TEAM_REL)
        return int(team.get("concurrency_rules", {}).get("max_active_tasks", 10))
    except (OSError, ValueError, TypeError):
        return 10


def validate_data(data, team: dict) -> list[str]:
    errors: list[str] = []
    if not isinstance(data, dict):
        return ["ops/tasks.json: top level must be an object"]
    if data.get("version") != 1:
        errors.append("ops/tasks.json: version must be 1")
    tasks = data.get("tasks")
    if not isinstance(tasks, list):
        return errors + ["ops/tasks.json: 'tasks' must be a list"]
    seen_ids: set[str] = set()
    seen_keys: dict[str, str] = {}
    by_id = {}
    max_concurrent = concurrency_cap()
    for t in tasks:
        if isinstance(t, dict) and isinstance(t.get("id"), str):
            by_id[t["id"]] = t
    active = 0
    for i, t in enumerate(tasks):
        where = f"tasks[{i}]"
        if not isinstance(t, dict):
            errors.append(f"{where}: must be an object")
            continue
        tid = t.get("id", "")
        where = f"task {tid or i}"
        if not isinstance(tid, str) or not ID_RE.match(tid):
            errors.append(f"{where}: invalid id")
        elif tid in seen_ids:
            errors.append(f"{where}: duplicate id")
        else:
            seen_ids.add(tid)
        if not isinstance(t.get("title"), str) or not t["title"].strip():
            errors.append(f"{where}: missing title")
        if t.get("kind") not in KINDS:
            errors.append(f"{where}: invalid kind '{t.get('kind')}'")
        role = t.get("role")
        if role not in team:
            errors.append(f"{where}: unknown role '{role}'")
        status = t.get("status")
        if status not in STATES:
            errors.append(f"{where}: invalid status '{status}'")
        if status in ACTIVE_STATES:
            active += 1
        key = t.get("dedupe_key")
        if key is not None:
            if not isinstance(key, str) or not KEY_RE.match(key):
                errors.append(f"{where}: invalid dedupe_key '{key}'")
            elif status in RESERVED_STATES:
                other = seen_keys.get(key.lower())
                if other and other != tid:
                    errors.append(f"{where}: dedupe_key '{key}' already held by {other}")
                seen_keys[key.lower()] = tid
        deps = t.get("deps", [])
        if not isinstance(deps, list) or not all(isinstance(d, str) for d in deps):
            errors.append(f"{where}: deps must be a list of task ids")
        else:
            for d in deps:
                if d not in by_id:
                    errors.append(f"{where}: unknown dependency '{d}'")
                elif d == tid:
                    errors.append(f"{where}: depends on itself")
        attempts = t.get("attempts", 0)
        max_retries = t.get("max_retries", 3)
        if not isinstance(attempts, int) or attempts < 0:
            errors.append(f"{where}: attempts must be a non-negative integer")
        if not isinstance(max_retries, int) or max_retries < 0:
            errors.append(f"{where}: max_retries must be a non-negative integer")
        if t.get("approval") is not None and not isinstance(t.get("approval"), dict):
            errors.append(f"{where}: approval must be an object")
    if active > max_concurrent:
        errors.append(f"ops/tasks.json: {active} active tasks exceed the concurrency cap of {max_concurrent}")
    return errors


def find(data, tid):
    for t in data["tasks"]:
        if t["id"] == tid:
            return t
    return None


def cmd_validate(args) -> int:
    team = load_team()
    data = load_json(TASKS_REL)
    errors = validate_data(data, team)
    if errors:
        print(f"Validation failed with {len(errors)} error(s):")
        for e in errors:
            print("  -", e)
        return 1
    print(f"OK: {len(data['tasks'])} task(s) validated.")
    return 0


def cmd_add(args) -> int:
    team = load_team()
    data = load_json(TASKS_REL)
    if args.role not in team:
        print(f"Unknown role '{args.role}'. Known: {', '.join(sorted(team))}")
        return 1
    if find(data, args.id):
        print(f"Task '{args.id}' already exists.")
        return 1
    key = None
    if args.repo and args.issue:
        key = f"{args.repo}#{args.issue}"
    if key:
        for t in data["tasks"]:
            if (t.get("dedupe_key") or "").lower() == key.lower() and t.get("status") in RESERVED_STATES:
                print(f"Duplicate: '{key}' is already tracked by task {t['id']} ({t['status']}).")
                return 1
    deps = [d.strip() for d in (args.deps or "").split(",") if d.strip()]
    for d in deps:
        if not find(data, d):
            print(f"Unknown dependency '{d}'.")
            return 1
    now = utcnow()
    task = {
        "id": args.id,
        "title": args.title,
        "kind": args.kind,
        "role": args.role,
        "status": "pending",
        "priority": args.priority,
        "repo": args.repo,
        "issue": args.issue,
        "dedupe_key": key,
        "deps": deps,
        "owner": None,
        "attempts": 0,
        "max_retries": 3,
        "lease_expires_at": None,
        "branch": None,
        "artifacts": [],
        "notes": [],
        "created": now,
        "updated": now,
    }
    if not deps:
        task["status"] = "ready"
    data["tasks"].append(task)
    errors = validate_data(data, team)
    if errors:
        print("Cannot add task:")
        for e in errors:
            print("  -", e)
        return 1
    save_tasks(data)
    print(f"Added {task['id']} [{task['status']}] {task['title']}")
    return 0


def cmd_claim(args) -> int:
    team = load_team()
    data = load_json(TASKS_REL)
    t = find(data, args.id)
    if not t:
        print(f"Unknown task '{args.id}'.")
        return 1
    for d in t.get("deps", []):
        dep = find(data, d)
        if dep and dep.get("status") != "done":
            print(f"Blocked by dependency {d} ({dep.get('status')}).")
            return 1
    if t["status"] not in ("pending", "ready", "blocked"):
        print(f"Task {args.id} is {t['status']} and cannot be claimed.")
        return 1
    if args.owner not in team:
        print(f"Unknown owner role '{args.owner}'.")
        return 1
    ttl = args.ttl_minutes
    t["status"] = "in_progress"
    t["owner"] = args.owner
    t["lease_expires_at"] = (datetime.now(timezone.utc) + timedelta(minutes=ttl)).strftime("%Y-%m-%dT%H:%M:%SZ")
    t["updated"] = utcnow()
    t.setdefault("notes", []).append({"at": t["updated"], "role": args.owner, "text": f"claimed (lease {ttl}m)"})
    errors = validate_data(data, team)
    if errors:
        print("Cannot claim:")
        for e in errors:
            print("  -", e)
        return 1
    save_tasks(data)
    print(f"Claimed {args.id} by {args.owner} until {t['lease_expires_at']}.")
    return 0


def cmd_update(args) -> int:
    team = load_team()
    data = load_json(TASKS_REL)
    t = find(data, args.id)
    if not t:
        print(f"Unknown task '{args.id}'.")
        return 1
    new_status = args.status or t["status"]
    if new_status != t["status"]:
        if new_status not in TRANSITIONS[t["status"]]:
            print(f"Illegal transition {t['status']} -> {new_status}.")
            return 1
        t["status"] = new_status
        if new_status in ("done", "cancelled", "failed"):
            t["owner"] = None
            t["lease_expires_at"] = None
    if args.owner is not None:
        if args.owner and args.owner not in team:
            print(f"Unknown owner role '{args.owner}'.")
            return 1
        t["owner"] = args.owner or None
    if args.branch is not None:
        t["branch"] = args.branch
    if args.evidence:
        for e in args.evidence:
            if e not in t.setdefault("artifacts", []):
                t["artifacts"].append(e)
    if args.note:
        t.setdefault("notes", []).append({"at": utcnow(), "role": args.role or t.get("owner") or "manager", "text": args.note})
    if args.result:
        t["result"] = args.result
    if args.pr_url:
        t["pr_url"] = args.pr_url
    if args.approval:
        t["approval"] = {"by": args.approval, "at": utcnow()}
    t["updated"] = utcnow()
    errors = validate_data(data, team)
    if errors:
        print("Cannot update:")
        for e in errors:
            print("  -", e)
        return 1
    save_tasks(data)
    print(f"Updated {args.id}: status={t['status']} owner={t.get('owner')}")
    return 0


def cmd_retry(args) -> int:
    team = load_team()
    data = load_json(TASKS_REL)
    t = find(data, args.id)
    if not t:
        print(f"Unknown task '{args.id}'.")
        return 1
    max_retries = t.get("max_retries", 3)
    if t.get("attempts", 0) >= max_retries:
        print(f"Task {args.id} already used {t['attempts']}/{max_retries} retries; mark it failed and escalate.")
        return 1
    t["attempts"] = t.get("attempts", 0) + 1
    t["status"] = "ready"
    t["owner"] = None
    t["lease_expires_at"] = None
    t["updated"] = utcnow()
    t.setdefault("notes", []).append({"at": t["updated"], "role": "manager", "text": f"retry {t['attempts']}/{max_retries}: {args.reason}"})
    save_tasks(data)
    print(f"Retry {t['attempts']}/{max_retries} scheduled for {args.id}.")
    return 0


def cmd_next(args) -> int:
    data = load_json(TASKS_REL)
    by_id = {t["id"]: t for t in data["tasks"]}
    rows = []
    for t in data["tasks"]:
        if t["status"] not in ("pending", "ready"):
            continue
        if args.role and t.get("role") != args.role:
            continue
        if all(by_id.get(d, {}).get("status") == "done" for d in t.get("deps", [])):
            rows.append(t)
    rows.sort(key=lambda t: (t.get("priority", 99), t.get("created", "")))
    if not rows:
        print("No ready tasks.")
        return 0
    for t in rows:
        print(f"{t['id']}  p{t.get('priority', 99)}  [{t['status']}]  {t['role']:<12} {t['title']}")
    return 0


def cmd_list(args) -> int:
    data = load_json(TASKS_REL)
    for t in data["tasks"]:
        if args.status and t["status"] != args.status:
            continue
        print(f"{t['id']}  {t['status']:<24} {t.get('role',''):<12} att={t.get('attempts',0)}/{t.get('max_retries',3)}  {t['title']}")
    return 0


def build_daily(data, day: str) -> str:
    tasks = data.get("tasks", [])
    def bucket(*states):
        return [t for t in tasks if t["status"] in states]
    lines = [f"# OpenSourceAid daily report — {day}", ""]
    lines.append("## 1. Projects discovered today")
    disc = [t for t in tasks if t.get("kind") == "discovery"]
    lines.append(f"- discovery tasks: {len(disc)} ({', '.join(t['id'] for t in disc) or 'none'})")
    lines.append("")
    lines.append("## 2. Evaluations today")
    ev = bucket("done")
    ev = [t for t in ev if t.get("kind") == "evaluation"] + [t for t in tasks if t.get("kind") == "evaluation" and t["status"] in ACTIVE_STATES]
    lines.append(f"- evaluation tasks tracked: {len(ev)}")
    lines.append("")
    lines.append("## 3. In development")
    for t in tasks:
        if t.get("kind") == "development" and t["status"] in ("dispatched", "in_progress", "blocked"):
            lines.append(f"- {t['id']} {t['title']} — {t['status']} (owner: {t.get('owner') or 'unassigned'}, retries {t.get('attempts',0)}/{t.get('max_retries',3)})")
    lines.append("")
    lines.append("## 4. Passed testing")
    for t in tasks:
        if t["status"] in ("review", "awaiting_owner_approval", "done") and t.get("kind") in ("development", "docs"):
            lines.append(f"- {t['id']} {t['title']} — {t['status']}")
    lines.append("")
    lines.append("## 5. PRs waiting for owner approval")
    pending = [t for t in tasks if t["status"] == "awaiting_owner_approval"]
    for t in pending:
        lines.append(f"- {t['id']} {t['title']} — checklist: {', '.join(t.get('artifacts', [])) or 'missing'}")
    if not pending:
        lines.append("- none")
    lines.append("")
    lines.append("## 6. Submitted and merged PRs")
    for t in tasks:
        if t.get("pr_url"):
            lines.append(f"- {t['id']} {t['pr_url']} — {t['status']}")
    if not any(t.get("pr_url") for t in tasks):
        lines.append("- none recorded in this ledger")
    lines.append("")
    lines.append("## 7. Maintainer feedback")
    for t in tasks:
        if t.get("feedback"):
            lines.append(f"- {t['id']}: {t['feedback']}")
    lines.append("- see task notes for details")
    lines.append("")
    lines.append("## 8. Token usage and cost")
    lines.append("- not reported by this local ledger; attach Orca usage export when available")
    lines.append("")
    lines.append("## 9. Blockers")
    blocked = bucket("blocked")
    for t in blocked:
        lines.append(f"- {t['id']} {t['title']} — {t.get('notes', [{}])[-1].get('text', 'blocked')}")
    if not blocked:
        lines.append("- none")
    lines.append("")
    lines.append("## 10. Next step")
    nxt = [t for t in tasks if t["status"] in ("ready", "pending")]
    nxt.sort(key=lambda t: (t.get("priority", 99), t.get("created", "")))
    for t in nxt[:10]:
        lines.append(f"- {t['id']} {t['title']} ({t['role']})")
    if not nxt:
        lines.append("- none queued")
    lines.append("")
    return "\n".join(lines)


def cmd_daily(args) -> int:
    data = load_json(TASKS_REL)
    day = args.date or datetime.now(timezone.utc).strftime("%Y-%m-%d")
    text = build_daily(data, day)
    if args.write:
        path = os.path.join(ROOT, "ops", "reports", f"daily-{day}.md")
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8", newline="\n") as f:
            f.write(text)
        print(f"Wrote {os.path.relpath(path, ROOT)}")
    else:
        print(text)
    return 0


def main(argv=None) -> int:
    p = argparse.ArgumentParser(description="OpenSourceAid task ledger")
    sub = p.add_subparsers(dest="cmd", required=True)

    sub.add_parser("validate").set_defaults(func=cmd_validate)

    a = sub.add_parser("add")
    a.add_argument("--id", required=True)
    a.add_argument("--title", required=True)
    a.add_argument("--kind", required=True, choices=sorted(KINDS))
    a.add_argument("--role", required=True)
    a.add_argument("--repo")
    a.add_argument("--issue", type=int)
    a.add_argument("--priority", type=int, default=3)
    a.add_argument("--deps", default="")
    a.set_defaults(func=cmd_add)

    c = sub.add_parser("claim")
    c.add_argument("--id", required=True)
    c.add_argument("--owner", required=True)
    c.add_argument("--ttl-minutes", type=int, default=120)
    c.set_defaults(func=cmd_claim)

    u = sub.add_parser("update")
    u.add_argument("--id", required=True)
    u.add_argument("--status")
    u.add_argument("--owner")
    u.add_argument("--role")
    u.add_argument("--branch")
    u.add_argument("--evidence", action="append")
    u.add_argument("--note")
    u.add_argument("--result")
    u.add_argument("--pr-url")
    u.add_argument("--approval")
    u.set_defaults(func=cmd_update)

    r = sub.add_parser("retry")
    r.add_argument("--id", required=True)
    r.add_argument("--reason", required=True)
    r.set_defaults(func=cmd_retry)

    n = sub.add_parser("next")
    n.add_argument("--role")
    n.set_defaults(func=cmd_next)

    l = sub.add_parser("list")
    l.add_argument("--status")
    l.set_defaults(func=cmd_list)

    d = sub.add_parser("daily")
    d.add_argument("--date")
    d.add_argument("--write", action="store_true")
    d.set_defaults(func=cmd_daily)

    args = p.parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
