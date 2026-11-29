---
name: cherry-pick
description: Pick skills from other plugins or repos into your own plugin, with licence checks, attribution and your tweaks. Use on "cherry-pick skills".
---

# Cherry-pick

Collects chosen skills from anywhere (GitHub repos, other plugins, marketplaces, directories)
into one of the user's own plugins, public or private. Copying is the exception, adapting is
normal, and "inspired" (write your own from the idea) is always available. Every pick is
licence-checked, attributed and pinned to a commit.

Read first: `references/profile.md`, `references/vetting.md`, `references/licensing.md`,
`references/placement.md`. Script: `scripts/skillpack.py` (stdlib Python + git).

## Inputs

- Sources: repo URLs, `owner/repo` + skill path, plugin names, or a `find-skills` shortlist.
- The user's tweaks per skill, if any ("make it use my bank's CSV format", "drop the PDF part").
- Target: an existing plugin, a new plugin name, or "loose"; marketplace public or private.
  Missing → propose from the profile and the subject, and say which in a sentence.

## Steps

1. **Profile.** Read `profile.json` in the data folder, resolved by `CLAUDE_PLUGIN_DATA="${CLAUDE_PLUGIN_DATA}" PLUGIN_DATA_OVERRIDE="${user_config.data_dir}" bash "${CLAUDE_PLUGIN_ROOT}/scripts/overlay-paths.sh" dir`; missing → run `setup`.
2. **Fetch** each source repo once into its own staging folder:
   `python3 -I "${CLAUDE_PLUGIN_ROOT}/scripts/skillpack.py" fetch <owner/repo> [--ref <sha|tag>]`.
   It returns the pinned `commit`, `local_path` and the skill folders found.
3. **Vet** every picked folder per `vetting.md`. Several sources: one subagent per repo
   in parallel, each returning keep / adapt / inspired-only / reject with reasons.
4. **Licence** each kept skill against the target:
   `python3 -I "${CLAUDE_PLUGIN_ROOT}/scripts/skillpack.py" licence <local_path> --skill-dir <path> --target public|private --mode verbatim|adapted|inspired`.
   `blocked` → offer `inspired` or asking the author; never copy anyway.
5. **Confirm the plan** in one table: skill → mode → target plugin → marketplace → licence verdict
   → planned changes. Wait for a yes if anything goes public or a verdict has conditions;
   otherwise proceed.
6. **Write** into `<target>/skills/<name>/` (rename on a clash or a vague name; frontmatter `name`
   = folder name):
   - `verbatim`: copy the folder; drop only directory-site files (`metadata.json`, eval logs).
   - `adapted`: copy, then apply the user's tweaks and fit the target plugin's conventions
     (its CLAUDE.md/README, paths, tools). Rewrite `description` to say when to use it.
   - `inspired`: write a new skill from the idea and the user's tweaks without the upstream text
     open in front of you; delegate to a subagent given only a summary of the idea.
   Add the `## Sources` line per `licensing.md`.
7. **Record** each one:
   `python3 -I "${CLAUDE_PLUGIN_ROOT}/scripts/skillpack.py" record <target> --skill <name> --repo <o/r> --path <path> --commit <sha> --licence <spdx> --mode <mode> --changes "<what changed>" --licence-file <licence_file from step 4> [--copyright "<line>"]`.
   Skip `--licence-file` for `inspired`.
8. **Package and publish** per `placement.md`: new plugin scaffold or version bump, README
   skills table with the third-party note, commit, push, register in the chosen marketplace.
9. **Report**: per skill, where it went, mode, licence, changes; what was rejected and why; the
   install line. Delete the staging folders.

## Notes

- Private plugin ≠ licence-free: the same verdicts apply, only copyleft eases up.
- Don't silently "improve" verbatim copies; any change makes it `adapted`.
- Later updates: `upstream-check`.
