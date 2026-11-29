---
name: setup
description: Set up Skill Cherry-Picker: your public and private marketplaces, plugin folder, author and default licence. Use on "set up cherry-picker".
---

# Setup

Writes `${WORKSPACE:skill-cherry-picker}/profile.json` per `references/profile.md`.

## Steps

1. Read the existing profile, if any, and show it. Update only what the user changes.
2. Detect what you can before asking:
   - marketplaces: `~/.claude/plugins/known_marketplaces.json` and `claude plugin marketplace list`;
     for each the user owns, find its local clone and read `.claude-plugin/marketplace.json`
     `name`; get visibility with `gh repo view <repo> --json visibility`;
   - author and GitHub owner: `gh api user --jq '.login,.name,.html_url'`, `git config user.name`;
   - plugins folder: the common parent of the marketplace's plugin clones, if obvious.
3. Ask only for what detection didn't settle, in one question set: which marketplaces are theirs
   and public vs private, default licence for new plugins (MIT unless they say), any extra skill
   folders for `gather-own`.
4. Write the profile, show it, and say where it is.

## Data storage

Only `${WORKSPACE:skill-cherry-picker}/profile.json`. Nothing personal goes in the plugin.
