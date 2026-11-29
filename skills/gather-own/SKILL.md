---
name: gather-own
description: Gather your own skills scattered across folders and plugins into one private or public plugin. Use on "collect my skills".
---

# Gather own skills

The user's own skills drift: some loose in `~/.claude/skills`, some in project `.claude/skills`,
some inside plugins where they no longer fit. This collects chosen ones into one plugin and
ships it to the user's public or private marketplace.

Read first: `references/profile.md`, `references/placement.md`.

## Steps

1. **Profile**: `profile.json` in the data folder, resolved by `CLAUDE_PLUGIN_DATA="${CLAUDE_PLUGIN_DATA}" PLUGIN_DATA_OVERRIDE="${user_config.data_dir}" bash "${CLAUDE_PLUGIN_ROOT}/scripts/overlay-paths.sh" dir` (run `setup` if missing).
2. **Sweep** for SKILL.md files: `~/.claude/skills/*/`, `*/.claude/skills/*/` under the user's code
   folders, plugin clones in `plugins_dir`, and `skill_sources` from the profile. Frontmatter only
   (`name`, `description`), via a subagent if there are many. Exclude marketplace caches
   (`~/.claude/plugins/cache`, `marketplaces/`): those are installed copies, not sources.
3. **Group** by subject and show: skill, where it lives, one-line description, duplicates
   (same name or same job in two places: newest modified wins unless the user says otherwise).
4. **Ask** which to gather and into what: an existing plugin or a new one (name it for the subject),
   public or private marketplace. A skill containing personal details (names, accounts, paths,
   private URLs) can only go public after its personal parts move to a user-data profile; flag them.
5. **Copy or move.** Default is copy. Move (delete from the source) only on an explicit yes, after
   the new plugin is pushed and installed, and never for a skill inside someone else's plugin.
6. Anything in the sweep written by someone else (an upstream `## Sources` line, a licence file in
   the folder, a different author) goes through `cherry-pick`'s licence step instead.
7. **Package and publish** per `placement.md`. Report: what moved where, what stayed, the install line.
