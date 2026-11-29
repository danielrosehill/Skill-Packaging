# Skill Cherry-Picker — maintainer notes

- Release tier: **small** (`v1.0`, `v1.1`, …). `plugin.json` `version` maps `v1.N` -> `1.N.0`; keep the marketplace entry in step.
- Scope: package existing skills (others' or the user's own) into the user's plugins. Ideating new skills is `skills-pusher` (danielrosehill/Skills-Pusher); writing skills from scratch is the user's skill-authoring tooling.
- `scripts/cherry.py`: stdlib + git only. Licence detection order: skill-folder licence file, SKILL.md `license:` frontmatter (ignored when it only points elsewhere, e.g. anthropics/skills' "Complete terms in LICENSE.txt"), repo root, plugin.json/package.json. Proprietary is the last pattern so BSD/MIT texts containing "All rights reserved" still classify correctly.
- Tested 2026-11-29: `fetch anthropics/skills` (commit e4bb5d9; skills/docx and skills/skill-creator carry Apache-2.0 LICENSE.txt), synthetic MIT and "all rights reserved" repos (allowed / blocked), `record` + `outdated` on a temp plugin, `register` against a copy of a real marketplace.json.
- Policy is conservative on purpose: no licence = blocked even for private plugins; `inspired` is the escape hatch. Don't loosen without a reason recorded here.
- No personal details in the repo; the profile is `profile.json` in the data folder, resolved by `scripts/overlay-paths.sh` (copy of the Public-Plugin-Private-Overlay 1.1.0 reference resolver), called from skill text so Claude Code substitutes `${CLAUDE_PLUGIN_DATA}` and `${user_config.data_dir}`.
