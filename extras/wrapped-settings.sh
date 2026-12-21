#!/usr/bin/env bash
# GitHub settings for DogukanK/wrapped-for-claude that match the write-up's rules.
# Read before re-running: rulesets are created, not updated, so running twice makes duplicates.
set -euo pipefail
repo=DogukanK/wrapped-for-claude
me=26206832 # GitHub user id of the repo owner

# 1. Release tags: only an admin may create v* tags; nobody may move or delete one.
gh api -X POST "repos/$repo/rulesets" --input - <<'JSON'
{
  "name": "release tags",
  "target": "tag",
  "enforcement": "active",
  "conditions": { "ref_name": { "include": ["refs/tags/v*"], "exclude": [] } },
  "rules": [ { "type": "creation" }, { "type": "update" }, { "type": "deletion" } ],
  "bypass_actors": [ { "actor_id": 5, "actor_type": "RepositoryRole", "bypass_mode": "always" } ]
}
JSON
# bypass is only for creation: update/deletion still block a stolen session from repointing a tag,
# but an admin can bypass every rule here. shortcut: one owner, so no second person to approve; upgrade
# to a separate admin when the project has one.

# 2. main: no force push, no deletion. The release workflow's record job fast-forwards main, so it still works.
# A required pull request is left out on purpose: it would stop the record job and direct pushes (main = deploy).
gh api -X POST "repos/$repo/rulesets" --input - <<'JSON'
{
  "name": "main",
  "target": "branch",
  "enforcement": "active",
  "conditions": { "ref_name": { "include": ["~DEFAULT_BRANCH"], "exclude": [] } },
  "rules": [ { "type": "deletion" }, { "type": "non_fast_forward" } ]
}
JSON

# 3. npm environment: a human approves every publish, and only v* tags may deploy to it.
gh api -X PUT "repos/$repo/environments/npm" --input - <<JSON
{
  "reviewers": [ { "type": "User", "id": $me } ],
  "deployment_branch_policy": { "protected_branches": false, "custom_branch_policies": true }
}
JSON
gh api -X POST "repos/$repo/environments/npm/deployment-branch-policies" -f name='v*' -f type=tag

echo "Done. On npmjs.com (by hand): add environment 'npm' to the trusted publisher, then turn on"
echo "'Require two-factor authentication and disallow tokens' under Settings > Publishing access."
