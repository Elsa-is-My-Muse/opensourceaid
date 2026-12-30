#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Build every generated file for OpenSourceAid from data/*.json.

Stdlib only. Output is deterministic so CI can run ``build.py --check``.

Generated files:
  - stats block in README.md (between <!-- STATS:START --> and <!-- STATS:END -->)
  - CONTRIBUTIONS.md
  - HALL_OF_FAME.md
  - docs/data.json
  - docs/badges/contributors.json
  - docs/badges/accepted-prs.json
"""
from __future__ import annotations

import argparse
import json
import os
import sys
from datetime import date

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

PR_STATUSES = ("merged", "accepted_manually", "open", "closed_unaccepted")
KINDS = ("pr", "patch", "review", "repro", "docs", "test", "translation", "other")

STATUS_LABEL = {
    "merged": "Merged",
    "accepted_manually": "Accepted manually",
    "open": "Open",
    "closed_unaccepted": "Closed (not accepted)",
    "delivered": "Delivered",
}

KIND_LABEL = {
    "pr": "Pull request",
    "patch": "Patch",
    "review": "Code review",
    "repro": "Repro / verification",
    "docs": "Documentation",
    "test": "Test",
    "translation": "Translation",
    "other": "Other",
}

TIERS = [
    # (key, English label, minimum accepted PRs)
    ("core", "Core Hand", 10),
    ("skilled", "Skilled Hand", 3),
    ("rising", "Rising Hand", 1),
    ("newcomer", "Newcomer", 0),
]

STATS_START = "<!-- STATS:START -->"
STATS_END = "<!-- STATS:END -->"


def read_json(rel: str, default):
    path = os.path.join(ROOT, rel)
    if not os.path.exists(path):
        return default
    with open(path, "r", encoding="utf-8-sig") as f:
        return json.load(f)


def clean(value) -> str:
    return " ".join(str(value or "").split())


def md_cell(value) -> str:
    text = clean(value).replace("|", "\\|")
    return text if text else "—"


def canonical_url(url: str) -> str:
    """Normalise PR/issue URLs for de-duplication (drop fragments and trailing slashes)."""
    return clean(url).split("#", 1)[0].rstrip("/").lower()


def tier_for(accepted: int) -> tuple[str, str]:
    for key, label, threshold in TIERS:
        if accepted >= threshold:
            return key, label
    return "newcomer", "Newcomer"


def load_data():
    meta = read_json("data/meta.json", {})
    contributions = read_json("data/contributions.json", {"version": 1, "records": []})
    volunteers = read_json("data/volunteers.json", {"version": 1, "volunteers": []})
    return meta, contributions, volunteers


def compute(meta, contributions, volunteers):
    records = contributions.get("records", []) or []
    # De-duplicate by upstream PR/issue URL: one PR counts once site-wide, even with co-authors.
    def record_credits(rec) -> list:
        out = []
        raw = [rec.get("contributor", "")] + list(rec.get("co_contributors") or [])
        for login in raw:
            login = clean(login)
            if login and login.lower() not in [x.lower() for x in out]:
                out.append(login)
        return out

    seen = {}
    duplicates = []
    for rec in records:
        key = canonical_url(rec.get("url", "")) or clean(rec.get("id", ""))
        if key in seen:
            # Same PR logged twice: count it once, but keep every credited person.
            kept_credits = seen[key].setdefault("_credits", record_credits(seen[key]))
            for login in record_credits(rec):
                if login.lower() not in [x.lower() for x in kept_credits]:
                    kept_credits.append(login)
            duplicates.append(rec)
            continue
        copy = dict(rec)
        copy["_credits"] = record_credits(rec)
        seen[key] = copy
    recs = sorted(seen.values(), key=lambda r: (r.get("date", ""), r.get("id", "")), reverse=True)

    pr_records = [r for r in recs if r.get("kind") == "pr"]
    other_records = [r for r in recs if r.get("kind") != "pr"]

    status_counts = {s: 0 for s in PR_STATUSES}
    for r in pr_records:
        st = r.get("status", "open")
        status_counts[st] = status_counts.get(st, 0) + 1
    accepted = status_counts.get("merged", 0) + status_counts.get("accepted_manually", 0)

    projects = sorted({clean(r.get("repo", "")) for r in recs if clean(r.get("repo", ""))})

    # People = anyone credited on a verified record + registered volunteers.
    people: dict[str, dict] = {}

    def person(login: str) -> dict:
        login = clean(login).lower()
        if login not in people:
            people[login] = {
                "github": login,
                "display_name": "",
                "skills": [],
                "interests": [],
                "timezone": "",
                "intro": "",
                "links": [],
                "registered": False,
                "pr": {"total": 0, "merged": 0, "accepted_manually": 0, "open": 0, "closed_unaccepted": 0},
                "other": 0,
                "accepted": 0,
                "records": 0,
            }
        return people[login]

    for v in volunteers.get("volunteers", []) or []:
        p = person(v.get("github", ""))
        p["registered"] = True
        for field in ("display_name", "timezone", "intro"):
            if v.get(field):
                p[field] = clean(v[field])
        for field in ("skills", "interests"):
            if isinstance(v.get(field), list):
                p[field] = [clean(x) for x in v[field] if clean(x)]
        if isinstance(v.get("links"), list):
            p["links"] = [x for x in v["links"] if isinstance(x, dict) and x.get("url")]

    for r in recs:
        for login in r.get("_credits") or record_credits(r):
            if not clean(login):
                continue
            p = person(login)
            p["records"] += 1
            if r.get("kind") == "pr":
                st = r.get("status", "open")
                p["pr"]["total"] += 1
                if st in p["pr"]:
                    p["pr"][st] += 1
            else:
                p["other"] += 1

    for p in people.values():
        p["accepted"] = p["pr"]["merged"] + p["pr"]["accepted_manually"]
        p["tier_key"], p["tier"] = tier_for(p["accepted"])
        p["name"] = p["display_name"] or p["github"]

    contributor_logins = set()
    for r in recs:
        for login in r.get("_credits") or record_credits(r):
            if clean(login):
                contributor_logins.add(clean(login).lower())

    as_of = max([r.get("date", "") for r in recs], default="") or clean(meta.get("created", "")) or date.today().isoformat()

    stats = {
        "contributors": len(contributor_logins),
        "volunteers_registered": len([p for p in people.values() if p["registered"]]),
        "projects": len(projects),
        "records_total": len(recs),
        "pr_total": len(pr_records),
        "merged": status_counts.get("merged", 0),
        "accepted_manually": status_counts.get("accepted_manually", 0),
        "accepted": accepted,
        "open": status_counts.get("open", 0),
        "closed_unaccepted": status_counts.get("closed_unaccepted", 0),
        "other_total": len(other_records),
        "as_of": as_of,
    }
    return recs, pr_records, other_records, people, stats


def fmt_links(links) -> str:
    out = []
    for item in links or []:
        if isinstance(item, dict) and item.get("url"):
            out.append(f"[{md_cell(item.get('label') or item['url'])}]({clean(item['url'])})")
    return " · ".join(out)


def render_readme_stats(stats) -> str:
    lines = [STATS_START]
    if stats["records_total"] == 0:
        lines.append(
            "**No verified contributions yet — the first name on the wall could be yours.** "
            "Bring a bug fix, a test, a review, a translation, or a spare GPU."
        )
    else:
        lines.append(
            f"**{stats['contributors']} contributors · {stats['projects']} projects · "
            f"{stats['pr_total']} PRs recorded · {stats['accepted']} accepted · "
            f"{stats['other_total']} other deliveries**"
        )
    lines.append("")
    lines.append(
        f"*Auto-generated from `data/*.json` — as of **{stats['as_of']}**. "
        "Do not edit by hand; run `python scripts/build.py`.*"
    )
    lines.append("")
    lines.append("[Full contribution ledger](CONTRIBUTIONS.md) · [Hall of Fame](HALL_OF_FAME.md) · [Live dashboard](https://elsa-is-my-muse.github.io/opensourceaid/)")
    lines.append(STATS_END)
    return "\n".join(lines)


def render_contributions(meta, recs, pr_records, other_records, people, stats) -> str:
    name = clean(meta.get("name", "OpenSourceAid"))
    L = []
    add = L.append
    add(f"# {name} — Contribution Ledger")
    add("")
    add("[Submit a project request](../../issues/new?template=project-help.yml) · "
        "[Register a contribution](../../issues/new?template=contribution.yml) · "
        "[Hall of Fame](HALL_OF_FAME.md) · [Live dashboard](https://elsa-is-my-muse.github.io/opensourceaid/)")
    add("")
    add("## Verified results")
    add("")
    if stats["records_total"] == 0:
        add("No verified records yet. Once the first contribution is registered and checked against its public "
            "upstream link, it will appear here and on the dashboard automatically.")
        add("")
        add("**How to be the first:** pick an open request, fix or review one thing, then "
            "[register the contribution](../../issues/new?template=contribution.yml) with a public link.")
        add("")
        return "\n".join(L) + "\n"
    add(f"As of **{stats['as_of']}**, verified records from **{stats['contributors']} contributors** cover "
        f"**{stats['projects']} upstream projects**: **{stats['pr_total']} pull requests** "
        f"(**{stats['accepted']} accepted**) plus **{stats['other_total']} other deliveries** "
        "(patches, reviews, reproductions, docs, tests, translations).")
    add("")
    add("| Upstream PRs | Merged | Accepted manually | Open | Closed, not accepted |")
    add("| ---: | ---: | ---: | ---: | ---: |")
    add(f"| {stats['pr_total']} | {stats['merged']} | {stats['accepted_manually']} | {stats['open']} | {stats['closed_unaccepted']} |")
    add("")
    add("## By volunteer")
    add("")
    add("| Volunteer | Tier | PRs | Merged | Accepted manually | Open | Closed, not accepted | Other deliveries |")
    add("| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |")
    ordered = sorted(people.values(), key=lambda p: (-p["accepted"], -p["pr"]["total"], -p["other"], p["github"]))
    for p in ordered:
        if p["records"] == 0 and not p["registered"]:
            continue
        profile = f"profiles/{p['github']}.md"
        who = f"[{md_cell(p['name'])}](https://github.com/{p['github']})"
        add(f"| {who} | {p['tier'] if p['records'] else 'Registered volunteer'} | {p['pr']['total']} | "
            f"{p['pr']['merged']} | {p['pr']['accepted_manually']} | {p['pr']['open']} | "
            f"{p['pr']['closed_unaccepted']} | {p['other']} |")
    add("")
    add("## Pull request records")
    add("")
    add("| Date | Contributor | Project | Upstream link | Status | What was done |")
    add("| --- | --- | --- | --- | --- | --- |")
    for r in pr_records:
        parts = [f"[{md_cell(r.get('contributor', ''))}](https://github.com/{r.get('contributor', '')})"]
        for c in (r.get("co_contributors") or []):
            parts.append(f"[{md_cell(c)}](https://github.com/{c})")
        people_txt = ", ".join(parts)
        add(f"| {md_cell(r.get('date'))} | {people_txt} | {md_cell(r.get('repo'))} | "
            f"[link]({clean(r.get('url'))}) | {STATUS_LABEL.get(r.get('status'), r.get('status'))} | "
            f"{md_cell(r.get('summary'))} |")
    add("")
    add("## Other deliveries")
    add("")
    if other_records:
        add("| Date | Contributor | Type | Project | Public link | What was done |")
        add("| --- | --- | --- | --- | --- | --- |")
        for r in other_records:
            parts = [f"[{md_cell(r.get('contributor', ''))}](https://github.com/{r.get('contributor', '')})"]
            for c in (r.get("co_contributors") or []):
                parts.append(f"[{md_cell(c)}](https://github.com/{c})")
            people_txt = ", ".join(parts)
            add(f"| {md_cell(r.get('date'))} | {people_txt} | {KIND_LABEL.get(r.get('kind'), r.get('kind'))} | "
                f"{md_cell(r.get('repo'))} | [link]({clean(r.get('url'))}) | {md_cell(r.get('summary'))} |")
    else:
        add("No non-PR deliveries recorded yet.")
    add("")
    add("## Counting rules")
    add("")
    add("| Status | Evidence checked |")
    add("| --- | --- |")
    add("| Merged | The upstream repository shows this pull request as merged. |")
    add("| Accepted manually | The change landed another way: a maintainer confirms it, or the commit can be traced upstream. |")
    add("| Open | Still awaiting checks, review, or revisions upstream. |")
    add("| Closed, not accepted | Closed without evidence that the work was adopted. |")
    add("")
    add("- Accepted total = merged + accepted manually. Every pull request appears under one status only. "
        "A green test run, an approving review, and a real merge are three separate facts, each checked on its own.")
    add("- Each entry is keyed by upstream repository plus pull request number. A pull request with co-authors is "
        "listed for every contributor, yet counts once globally. Deliveries without a pull request (patch, review, "
        "reproduction, docs, test, translation) are recorded separately.")
    add("- New records start as pending in the registration issue or profile PR. Maintainers verify them against the "
        "public link before adding them to `data/contributions.json`. This page is generated from that file.")
    add("")
    add("[Back to home](README.md)")
    add("")
    return "\n".join(L) + "\n"


def render_hall_of_fame(meta, people, stats) -> str:
    name = clean(meta.get("name", "OpenSourceAid"))
    L = []
    add = L.append
    add(f"# {name} — Hall of Fame")
    add("")
    add("[Submit a project request](../../issues/new?template=project-help.yml) · "
        "[Register a contribution](../../issues/new?template=contribution.yml) · "
        "[Contribution ledger](CONTRIBUTIONS.md) · [Live dashboard](https://elsa-is-my-muse.github.io/opensourceaid/)")
    add("")
    add("Every verified contribution earns a place here. The wall is generated from `data/volunteers.json` and "
        "`data/contributions.json`, so it stays in sync with the ledger.")
    add("")
    add("## Tiers")
    add("")
    add("| Tier | What it takes |")
    add("| --- | --- |")
    add("| **Core Hand** | 10+ upstream pull requests merged or accepted manually. |")
    add("| **Skilled Hand** | 3+ upstream pull requests merged or accepted manually. |")
    add("| **Rising Hand** | At least one upstream pull request merged or accepted manually. |")
    add("| **Newcomer** | Any verified non-PR delivery — a review, reproduction, docs, test, or translation. |")
    add("| **Registered volunteer** | Signed up to help; first contribution on the way. |")
    add("")
    add("## Wall of Fame")
    add("")
    ordered = sorted(people.values(), key=lambda p: (-p["accepted"], -p["pr"]["total"], -p["other"], p["github"]))
    if not ordered:
        add("The wall is waiting for its first name. "
            "[Register a contribution](../../issues/new?template=contribution.yml) once you have shipped one, "
            "or [sign up as a volunteer](../../issues/new?template=join-volunteer.yml) so people can find you.")
        add("")
    else:
        for p in ordered:
            if p["records"] == 0 and not p["registered"]:
                continue
            title = f"### [{p['name']}](https://github.com/{p['github']})"
            badges = []
            if p["records"]:
                badges.append(f"**{p['tier']}**")
            if p["registered"]:
                badges.append("Registered volunteer")
            add(title + (" — " + " · ".join(badges) if badges else ""))
            add("")
            if p["intro"]:
                add(f"> {clean(p['intro'])}")
                add("")
            bits = []
            if p["pr"]["total"]:
                bits.append(f"PRs: {p['pr']['total']} (merged {p['pr']['merged']}, accepted manually "
                            f"{p['pr']['accepted_manually']}, open {p['pr']['open']}, closed {p['pr']['closed_unaccepted']})")
            if p["other"]:
                bits.append(f"Other deliveries: {p['other']}")
            if p["skills"]:
                bits.append("Skills: " + ", ".join(p["skills"]))
            if p["interests"]:
                bits.append("Interested in: " + ", ".join(p["interests"]))
            if p["timezone"]:
                bits.append("Timezone: " + p["timezone"])
            if p["links"]:
                bits.append("Links: " + fmt_links(p["links"]))
            for b in bits:
                add(f"- {b}")
            if p["records"]:
                add(f"- Details: [CONTRIBUTIONS.md](CONTRIBUTIONS.md)")
            add("")
    add("## How to join the wall")
    add("")
    add("1. [Sign up as a volunteer](../../issues/new?template=join-volunteer.yml) — optional, but it helps people find you.")
    add("2. Pick an open request from the [issues](../../issues) or any public project you already help.")
    add("3. Register the result in one [contribution issue](../../issues/new?template=contribution.yml) (one issue per batch).")
    add("4. Maintainers check the public link, add you to `data/volunteers.json` / `data/contributions.json` "
        "(or merge your profile PR), and the wall updates itself.")
    add("")
    add("[Back to home](README.md)")
    add("")
    return "\n".join(L) + "\n"


def render_dashboard_data(meta, recs, people, stats) -> dict:
    repo = clean(meta.get("repo", ""))
    volunteers = []
    ordered = sorted(people.values(), key=lambda p: (-p["accepted"], -p["pr"]["total"], -p["other"], p["github"]))
    for p in ordered:
        volunteers.append({
            "github": p["github"],
            "name": p["name"],
            "tier": p["tier"] if p["records"] else "",
            "tier_key": p["tier_key"] if p["records"] else "",
            "registered": p["registered"],
            "accepted": p["accepted"],
            "merged": p["pr"]["merged"],
            "accepted_manually": p["pr"]["accepted_manually"],
            "pr_total": p["pr"]["total"],
            "pr_open": p["pr"]["open"],
            "other": p["other"],
            "skills": p["skills"],
            "interests": p["interests"],
            "timezone": p["timezone"],
            "intro": p["intro"],
            "links": p["links"],
        })
    records = []
    for r in recs:
        records.append({
            "id": r.get("id", ""),
            "contributor": r.get("contributor", ""),
            "co_contributors": r.get("co_contributors", []) or [],
            "kind": r.get("kind", "pr"),
            "kind_label": KIND_LABEL.get(r.get("kind"), r.get("kind")),
            "repo": r.get("repo", ""),
            "url": r.get("url", ""),
            "status": r.get("status", ""),
            "status_label": STATUS_LABEL.get(r.get("status"), r.get("status", "")),
            "date": r.get("date", ""),
            "summary": clean(r.get("summary", "")),
        })
    return {
        "meta": {
            "name": clean(meta.get("name", "OpenSourceAid")),
            "tagline": clean(meta.get("tagline", "")),
            "repo": repo,
            "repo_url": f"https://github.com/{repo}" if repo and not repo.startswith("YOUR_") else "",
            "as_of": stats["as_of"],
        },
        "stats": stats,
        "tiers": [{"key": k, "label": label, "min_accepted": n} for k, label, n in TIERS],
        "volunteers": volunteers,
        "records": records,
    }


def badge_json(label: str, message, color: str) -> dict:
    return {"schemaVersion": 1, "label": label, "message": str(message), "color": color}


def outputs():
    """Return {relative_path: text_content} for every generated file."""
    meta, contributions, volunteers = load_data()
    recs, pr_records, other_records, people, stats = compute(meta, contributions, volunteers)

    # README stats block
    readme_path = os.path.join(ROOT, "README.md")
    with open(readme_path, "r", encoding="utf-8") as f:
        readme = f.read()
    if STATS_START not in readme or STATS_END not in readme:
        raise SystemExit("README.md is missing the STATS markers")
    head, rest = readme.split(STATS_START, 1)
    _, tail = rest.split(STATS_END, 1)
    new_readme = head + render_readme_stats(stats) + tail

    data = render_dashboard_data(meta, recs, people, stats)
    out = {
        "README.md": new_readme,
        "CONTRIBUTIONS.md": render_contributions(meta, recs, pr_records, other_records, people, stats),
        "HALL_OF_FAME.md": render_hall_of_fame(meta, people, stats),
        "docs/data.json": json.dumps(data, ensure_ascii=False, indent=2) + "\n",
        "docs/badges/contributors.json": json.dumps(badge_json("contributors", stats["contributors"], "2f6f4e"), ensure_ascii=False) + "\n",
        "docs/badges/accepted-prs.json": json.dumps(badge_json("accepted PRs", stats["accepted"], "b45309"), ensure_ascii=False) + "\n",
    }
    return out, stats


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="Build generated files for OpenSourceAid.")
    parser.add_argument("--check", action="store_true", help="Fail if any generated file is out of date.")
    args = parser.parse_args(argv)

    out, stats = outputs()
    changed = []
    for rel, content in out.items():
        path = os.path.join(ROOT, rel)
        current = None
        if os.path.exists(path):
            with open(path, "r", encoding="utf-8") as f:
                current = f.read()
        if current == content:
            continue
        changed.append(rel)
        if not args.check:
            os.makedirs(os.path.dirname(path), exist_ok=True)
            with open(path, "w", encoding="utf-8", newline="\n") as f:
                f.write(content)

    if args.check:
        if changed:
            print("Generated files are out of date:")
            for rel in changed:
                print("  -", rel)
            print("Run `python scripts/build.py` and commit the result.")
            return 1
        print("Generated files are up to date.")
        return 0

    print("Built files:")
    for rel in sorted(out):
        print(("  updated: " if rel in changed else "  ok:      ") + rel)
    print(
        f"Stats: {stats['contributors']} contributors, {stats['projects']} projects, "
        f"{stats['pr_total']} PRs ({stats['accepted']} accepted), {stats['other_total']} other deliveries, "
        f"as of {stats['as_of']}"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
