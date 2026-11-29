---
name: setup
description: Set up Skill Cherry-Picker: your public and private marketplaces, plugin folder, author and default licence. Use on "set up cherry-picker".
---

# Setup

Writes `profile.json` per `references/profile.md` into the data folder:
`CLAUDE_PLUGIN_DATA="${CLAUDE_PLUGIN_DATA}" PLUGIN_DATA_OVERRIDE="${user_config.data_dir}" bash "${CLAUDE_PLUGIN_ROOT}/scripts/overlay-paths.sh" dir`
(prints the folder; `bash ... overlay-paths.sh` without `dir` shows which rule chose it).

## Steps

0. **Data pattern.** If `${XDG_CONFIG_HOME:-~/.config}/plugin-data.env` is missing, offer the one-time
   choice of where plugins keep user data (the `public-private-overlay:data-pattern` skill if available;
   otherwise ask: overlay `~/.claude-user-data/<plugin>/` (recommended), XDG, Claude Code's plugin
   folder (deleted on uninstall), or a custom root, and write `PLUGIN_DATA_PATTERN` / `PLUGIN_DATA_ROOT`
   there). If it exists, don't ask. Then resolve the data folder.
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

Only `profile.json` in the data folder (and `plugin-data.env` in step 0, on a yes). Nothing personal goes in the plugin.
