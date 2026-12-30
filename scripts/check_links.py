#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Offline check of relative Markdown links in this repository.

GitHub renders a file at /<owner>/<repo>/blob/main/<path>; relative links are resolved against
that URL (so '../' also has to climb out of 'blob/main' + the file's directory).  This script
resolves every relative link the same way and fails if the target file (or /issues-style page)
does not exist.
"""
from __future__ import annotations

import os
import posixpath
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKIP_DIRS = {".git", "__pycache__", "node_modules"}
LINK_RE = re.compile(r"\]\(([^)\s]+)\)")
CODE_BLOCK_RE = re.compile(r"```.*?```", re.S)
INLINE_CODE_RE = re.compile(r"`[^`]*`")


def iter_markdown():
    for dirpath, dirnames, filenames in os.walk(ROOT):
        dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS]
        for fn in filenames:
            if fn.endswith(".md"):
                full = os.path.join(dirpath, fn)
                yield os.path.relpath(full, ROOT).replace("\\", "/"), full


def main() -> int:
    bad = []
    checked = 0
    for rel, full in iter_markdown():
        text = open(full, encoding="utf-8").read()
        text = CODING = INLINE_CODE_RE.sub("", CODE_BLOCK_RE.sub("", text))
        base = "/blob/main/" + (posixpath.dirname(rel) + "/" if posixpath.dirname(rel) else "")
        for m in LINK_RE.finditer(text):
            target = m.group(1)
            if target.startswith(("http://", "https://", "mailto:", "#", "<")) or "YOUR_" in target:
                continue
            clean = target.split("#", 1)[0].split("?", 1)[0]
            if not clean:
                continue
            checked += 1
            resolved = posixpath.normpath(posixpath.join(base, clean))
            if resolved.startswith(("/issues", "/discussions", "/releases", "/actions", "/pulls")):
                continue
            if resolved.startswith("/blob/main/"):
                target_rel = resolved[len("/blob/main/"):]
                if os.path.exists(os.path.join(ROOT, target_rel.replace("/", os.sep))):
                    continue
            bad.append((rel, target, resolved))
    if bad:
        print(f"Found {len(bad)} broken relative link(s) (of {checked} checked):")
        for rel, target, resolved in bad:
            print(f"  {rel}: {target} -> {resolved}")
        return 1
    print(f"OK: {checked} relative Markdown link(s) checked, all resolve.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
