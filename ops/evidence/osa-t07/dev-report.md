# osa-t07 dev report — platformio/platformio-core issue #5348

## Status: STOPPED at pre-flight (competing open PRs exist) — no code written, no branch/commit created

Per the task pre-flight gate ("if the issue is assigned/claimed or a competing PR exists or AI policy forbids this, stop and report why") and the hub ops README ("check the upstream issue's assignees, recent comments and linked PRs; if someone is already on it, cancel the task instead of duplicating work"), work stopped before any branch, code change, test run, or commit.

- Branch: none created (repository left on `develop`)
- Commit: none (base HEAD `219d5245763980b2c4b41469a9c975ae55d2b491`)
- Changed files: none
- Upstream writes: none (no comment, label, assignment, branch push, or PR)

## 1. Issue verification (2026-12-30)

Command:

```
gh api repos/platformio/platformio-core/issues/5348 --jq '{number,title,state,state_reason,user:.user.login,assignees:[.assignees[].login],labels:[.labels[].name],comments,created_at,updated_at,closed_at,body,html_url}'
```

Result:
- `state`: `open` (`closed_at: null`), not locked, `active_lock_reason: null`
- `assignees`: `[]`
- `labels`: `["help wanted", "build system"]`
- `user` (reporter): `sylque`
- `comments`: 3
- created `2026-01-08T21:50:21Z`, updated `2026-12-29T10:30:47Z`
- URL: https://github.com/platformio/platformio-core/issues/5348

Timeline (`gh api repos/platformio/platformio-core/issues/5348/timeline --paginate`):
- `renamed` (sylque, 2026-01-08)
- `cross-referenced` by issue #5481 (closed; "Stale .o survives git checkout to a different branch…") — unrelated SCons decider issue
- `commented` + `labeled` help wanted / build system (ivankravets, 2026-09-05)
- `commented` (Sigolnikov, 2026-12-27), `commented` (sylque, 2026-12-29), `mentioned` / `subscribed` (Sigolnikov, 2026-12-29)
- No `cross-referenced` PR event and no linked PR on #5348 itself.

Comments (`gh api repos/platformio/platformio-core/issues/5348/comments`):
1. `ivankravets` (2026-09-05): asks for a minimal reproducible project.
2. `Sigolnikov` (2026-12-27, https://github.com/platformio/platformio-core/issues/5348#issuecomment-8115809412): provides a small Windows repro (`Sigolnikov/platformio-5348-repro`, M5Stack StampS3, Arduino, two envs, `lib_ldf_mode = off`, one relative `symlink://` dep). States that starting `debug` from `c:\...` while `release` was built from `C:\...` recorded the lowercase drive in `Probe.pio-link`, the dependency graph said `No dependencies`, and compilation failed with `Probe.h: No such file or directory`. Explicitly says: "the path-resolution changes in #5559 and #5621 each restored the debug build when tested separately in local copies of Core", and links the symptom to #5421.
3. `sylque` (2026-12-29, reporter): confirms that in three older projects the `cwd` recorded in `.pio-link` differs only by drive-letter case (`C:\` vs `c:\`), and notes that deleting the environment's `libdeps` folder (the workaround) removes the stale link.

## 2. Related issue #5421

`gh api repos/platformio/platformio-core/issues/5421`:
- `state`: `open`, `assignees: []`, `comments: 0`, labels `["help wanted", "LDF"]`, reporter `sylque`, created `2026-03-29T19:24:49Z`, updated `2026-09-05T10:34:47Z`
- Title: "`lib_ldf_mode = off` fails to resolve symlinked dependencies on Windows (works on WSL)"
- Timeline cross-references: PR #5559 (2026-12-06), PR #5621 (2026-12-22), issue #5348 (2026-12-27)
- No assignees, no comments; the two PRs below are the only open implementations.

## 3. Competing PRs found

Searches:
- `gh search prs --repo platformio/platformio-core "5348"` → `[]`
- `gh pr list --repo platformio/platformio-core --state all --search "5348"` → `[]`
- `gh search issues --repo platformio/platformio-core "5348"` → issues #5348 and #5481 only (no PR)
- `gh search prs --repo platformio/platformio-core "5421"` → PR #5559 (open), PR #5621 (open)
- `gh pr list --repo platformio/platformio-core --state all --search "5421"` → PR #5559 (open), PR #5621 (open)

### PR #5559 — "Use the canonical path for symlinked libraries during dependency discovery"
- Author: `kaanbesk`, state `OPEN`, not draft, created `2026-12-06T16:29:06Z`, updated `2026-12-06T16:41:26Z`
- Body: "Refs #5421"; describes `symlink://` library disappearing from the dependency graph on Windows when actual dir `External` vs link spelling `external`; package manager returns canonical path while library builder receives link spelling; fix resolves the target once in `resolve_symlink` so both consumers get the same path. Reports regression test failing on original and passing with fix, and a native Windows project building/running.
- Files: `platformio/package/manager/_symlink.py` (+2/-2), `tests/package/test_manager.py` (+19)
- Diff essence: `resolve_symlink()` returns `os.path.realpath(pkg_dir)`; `get_symlinked_package()` uses `PackageItem(pkg_dir)` instead of `PackageItem(os.path.realpath(pkg_dir))`. Adds `test_symlink_resolves_to_installed_package_path`.
- Head commit: `f712fd52346ae48cde6ebd7aa98decdac3f2c73a` (base `d8c21353ee2eccae6ecb5a3a95f8e75612e8887a`)
- Reviews: none. Comments: only CLAassistant "All committers have signed the CLA."
- GitHub API: `mergeable: true`, `mergeable_state: "unstable"`; commit status only `license/cla: success`.
- Local check against current `develop` (`219d5245763980b2c4b41469a9c975ae55d2b491`): `git merge-tree --write-tree HEAD origin/pr-5559` succeeded cleanly (tree `d19cb18a44918d440d35653e72fe5c52cffeacef`); the only difference in `_symlink.py` between PR head and current `develop` is an unrelated copyright-address line.

### PR #5621 — "Resolve symlinked libraries to their real path so lib_ldf_mode = off finds them"
- Author: `rithikbr1974-afk`, state `OPEN`, not draft, created `2026-12-22T14:11:05Z`, updated `2026-12-22T14:11:15Z`
- Body: "Resolve #5421"; same root-cause analysis (`resolve_symlink()` in `GetLibBuilders()` uses `normpath(join(cwd, ...))` while `get_symlinked_package()` uses `realpath`; lowercase drive letter / junction in saved `cwd` makes paths differ; library silently left out of build; deleting `.pio/libdeps` rewrites link). Fix: `resolve_symlink()` returns `os.path.realpath(pkg_dir)` and `get_symlinked_package()` uses it as is. Reports `test_symlink_with_linked_cwd`, end-to-end native Windows build success, black/isort/pylint 10.00, `pytest tests/package -m "not integration"` 66 passed. PR body contains an AI attribution line ("Generated with Claude Code").
- Files: `platformio/package/manager/_symlink.py` (+7/-2), `tests/package/test_manager.py` (+33)
- Head commit: `2851121d87d7b31ff91e9b228742c4a72cfdf34e` (base `5a3833a6d55a58262525efaa8a88f3a165079c13`)
- Reviews: none. CLAassistant comment: CLA **not signed**.
- GitHub API: `mergeable: false`, `mergeable_state: "dirty"`. Local `git merge-tree --write-tree HEAD origin/pr-5621` reports a conflict in `tests/package/test_manager.py` (stage 1/2/3 entries; PR head based on older `develop`).

### Why these are competing fixes for this task
The task title scopes osa-t07 to the ".pio-link cwd case" of #5348, which is exactly the diagnosis in the issue's Dec 27–29 comment thread. Both open PRs change the same two functions in `platformio/package/manager/_symlink.py` in essentially the same way and both say they fix the described repro; #5348's comment explicitly names both as restoring the debug build. Any patch from this task would be a third duplicate competing PR for the same root cause. PR #5559 is the stronger candidate (CLA signed, cleanly mergeable with current `develop`, test included); PR #5621 currently conflicts and has an unsigned CLA.

## 4. Root cause in current `develop` (code reading, not executed)

Clone: `git clone --depth 50 https://github.com/platformio/platformio-core.git` into `G:/test/work/upstream/platformio-core`; default branch `develop`; HEAD `219d5245763980b2c4b41469a9c975ae55d2b491` (`Keep the custom project configuration in "pio test", "pio check" and "pio debug" (#5636)`, 2026-12-29T23:05:53+02:00); `git status --short` clean.

- `platformio/package/manager/_symlink.py:29-37` (`resolve_symlink`): builds `pkg_dir = os.path.normpath(os.path.join(data["cwd"], pkg_dir))`, preserving the case/spelling of `cwd` saved at install time (`install_symlink`, lines 49-62, writes `json.dump(dict(cwd=os.getcwd(), ...))`).
- `platformio/package/manager/_symlink.py:39-45` (`get_symlinked_package`): returns `PackageItem(os.path.realpath(pkg_dir))`, canonicalizing the path.
- `platformio/builder/tools/piolib.py:1110-1111` (`GetLibBuilders`): for `.pio-link` entries, calls `LibraryPackageManager.resolve_symlink(lib_dir)` and uses that non-canonical path directly as the `LibBuilder` path.
- `platformio/builder/tools/piolib.py:1026-1034` (`ProjectAsLibBuilder.process_dependencies`): matches a `lib_deps` package by `pkg.path != lb.path` string comparison. When `cwd` in the stale `.pio-link` differs in drive-letter case from the current working directory, package manager path is canonical (`C:\...`) and builder path is not (`c:\...`), so the declared dependency is skipped and compilation fails with missing headers. Deleting `.pio/libdeps/<env>` deletes the stale `.pio-link`, which is why the reporter's workaround works.

Both PR #5559 and PR #5621 fix this by making `resolve_symlink()` return `os.path.realpath(pkg_dir)` so both consumers receive the same path.

## 5. Repository policy check

- `CONTRIBUTING.md`: contributions require signing the Contributor License Agreement via cla-assistant; dev env uses `uv sync`; lint with `make before-commit`; tests with `make test`; then fork and submit PR. No AI-specific restriction stated.
- `README.md`: points to `CONTRIBUTING.md`; no additional contribution policy.
- `.github/`: contains `ISSUE_TEMPLATE.md` and `workflows/` only; **no PR template** (`PULL_REQUEST_TEMPLATE.md` absent).
- `SECURITY.md`: vulnerability reporting only.
- Policy grep: `grep -rniE "generative|ai-assisted|chatgpt|copilot|\bLLM\b|artificial intelligence" --include="*.md" --include="*.yml" --include="*.yaml" --include="*.toml" .` (excluding `.git`) returned no matches.
- Conclusion: no AI policy forbids this work; CLA signing would be required before any upstream PR (contributors must sign it themselves; PR #5621 shows the CLA check blocks otherwise). The stop reason is the competing open PRs, not policy.

## 6. Exact commands and results summary

All read-only. Working dir for git commands: `G:/test/work/upstream/platformio-core`.

| Command | Result |
| --- | --- |
| `ls -la /g/test/work/upstream/` | platformio-core not present before this task |
| `git clone --depth 50 https://github.com/platformio/platformio-core.git` | success; branch `develop`; HEAD `219d5245763980b2c4b41469a9c975ae55d2b491` |
| `gh api repos/platformio/platformio-core/issues/5348 --jq ...` | open, assignees `[]`, labels `help wanted`, `build system`, 3 comments, not locked |
| `gh api repos/platformio/platformio-core/issues/5348/timeline --paginate --jq ...` | events listed in §1; no linked PR |
| `gh api repos/platformio/platformio-core/issues/5348/comments --jq ...` | 3 comments listed in §1 (Sigolnikov names #5559/#5621 as fixes; reporter confirms cwd case mismatch) |
| `gh api repos/platformio/platformio-core/issues/5421` | open, assignees `[]`, 0 comments, cross-refs to #5559/#5621/#5348 |
| `gh search prs --repo platformio/platformio-core "5348"` | `[]` |
| `gh pr list --repo platformio/platformio-core --state all --search "5348" --json ...` | `[]` |
| `gh search prs --repo platformio/platformio-core "5421"` / `gh pr list ... --search "5421"` | PR #5559 (OPEN), PR #5621 (OPEN) |
| `gh pr view 5559 --repo platformio/platformio-core` / `gh api .../pulls/5559` | OPEN, CLA signed, mergeable=true/unstable, 2 files (+21/-2), head `f712fd52...` |
| `gh pr view 5621 --repo platformio/platformio-core` / `gh api .../pulls/5621` | OPEN, CLA not signed, mergeable=false/dirty, 2 files (+38/-2), head `2851121d...` |
| `gh pr diff 5559` / `gh pr diff 5621` | diffs as described in §3 |
| `git fetch --depth 50 origin pull/5559/head:refs/remotes/origin/pr-5559 pull/5621/head:refs/remotes/origin/pr-5621` | success |
| `git merge-tree --write-tree HEAD origin/pr-5559` | clean merge (tree `d19cb18a...`) |
| `git merge-tree --write-tree HEAD origin/pr-5621` | conflict in `tests/package/test_manager.py` |
| `grep -rniE "generative|ai-assisted|chatgpt|copilot|\bLLM\b|artificial intelligence" ...` | no matches |
| `git status --short` / `git branch --show-current` | clean / `develop` |

## 7. What was NOT done / NOT verified

- No branch `osa/osa-t07`, no code changes, no commit, no tests, no lint run (stopped at pre-flight per policy).
- No end-to-end reproduction of the ESP32 build (no ESP32 toolchain/framework downloaded; a native minimal repro would still be needed if the task is re-dispatched with an override).
- Did not verify whether #5348 has other contributing causes besides the `.pio-link` cwd case (e.g., build cache / stale `.o` as in closed #5481); the Dec 2026 issue thread focuses on the `.pio-link` cwd case, and that is the scope named in the task title.
- PR #5559 has no maintainer review yet; its GitHub merge state is "unstable" though the only visible status is `license/cla: success`; PR #5621 conflicts with current `develop` and its CLA is unsigned, so neither is guaranteed to merge. Did not inspect forks/branches outside GitHub search results.

## 8. Recommendation / what remains for the coordinator

1. Do not open a duplicate PR for #5348 while #5559 and #5621 are open for the same fix; consider cancelling/blocking osa-t07 (hub `tasks.json` still shows `in_progress`, owner `developer-2`, branch `null`) and re-checking #5421/#5348 for when one of the existing PRs is merged or closed.
2. If the coordinator wants a distinct, non-duplicative fix for #5348 (for example canonicalizing the `cwd` written by `install_symlink`/making existing stale `.pio-link` files recoverable without deletion, plus a Windows-style test), re-dispatch with an explicit override of the competing-PR gate and the scope decision; the fix would touch `platformio/package/manager/_symlink.py` and `tests/package/test_manager.py`, verified with `python -m pytest tests/package/test_manager.py` and `make before-commit`.
3. Human/owner must sign the CLA before any future upstream PR submission.
