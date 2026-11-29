---
name: upstream-check
description: Check cherry-picked skills for upstream changes and attribution gaps; port useful changes. Use on "update my picked skills".
---

# Upstream check

## Steps

1. `python3 -I "${CLAUDE_PLUGIN_ROOT}/scripts/skillpack.py" outdated <plugin_root>`: recorded commit vs
   upstream HEAD for every skill in `THIRD_PARTY.json`.
2. For each `upstream-moved` repo: `fetch` it, then
   `git -C <local_path> diff <recorded>..HEAD -- <path>` (fetch with `--ref` deep enough, or do a
   full clone if the shallow one lacks the old commit). No diff on the path → only bump the commit.
3. Summarise per skill: what upstream changed, and whether it matters for the user's version.
   Also re-run `licence`: a changed upstream licence applies to new changes only, but say so.
4. Port by hand on a yes: `verbatim` skills take the new version; `adapted` skills get the useful
   parts merged, never overwritten; `inspired` skills are only told about it.
5. `record` again with the new commit, bump the plugin version, commit, push.
6. Also audit attribution: every folder that has a `## Sources` line has a `THIRD_PARTY.json`
   row and a licence file where the mode needs one, and the reverse. Fix gaps.
