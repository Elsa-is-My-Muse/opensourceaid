#!/usr/bin/env bash
# Create the labels OpenSourceAid expects. Requires an authenticated GitHub CLI (`gh auth login`).
# Usage: bash scripts/init_labels.sh [owner/repo]
set -euo pipefail

if [ "${1:-}" != "" ]; then
  REPO="$1"
else
  REPO="$(gh repo view --json nameWithOwner -q .nameWithOwner)"
fi

echo "Creating labels in $REPO ..."
gh label create "help wanted"          --repo "$REPO" --color "b45309" --description "Project help request" --force
gh label create "contribution"         --repo "$REPO" --color "2f6f4e" --description "Contribution registration" --force
gh label create "volunteer"            --repo "$REPO" --color "2563eb" --description "Volunteer sign-up" --force
gh label create "community"            --repo "$REPO" --color "7c3aed" --description "Project recommendation, experience, partner search" --force
gh label create "needs-compute"        --repo "$REPO" --color "db2777" --description "Request could use spare compute" --force
gh label create "translation"          --repo "$REPO" --color "0891b2" --description "Translation help" --force
gh label create "pending review"       --repo "$REPO" --color "9ca3af" --description "Waiting on an upstream maintainer" --force
gh label create "verified"             --repo "$REPO" --color "16a34a" --description "Checked and recorded in data/" --force
gh label create "waiting for response" --repo "$REPO" --color "f59e0b" --description "No activity for 45 days" --force
gh label create "in progress"          --repo "$REPO" --color "1d4ed8" --description "Someone is actively looking at this" --force
gh label create "pinned"               --repo "$REPO" --color "111827" --description "Always keep open" --force
echo "Done."
